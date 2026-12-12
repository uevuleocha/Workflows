#!/usr/bin/env python3
"""Read-only coverage reconciliation and durable baseline management for workspace wikis."""

from __future__ import annotations

import argparse
import ast
import fnmatch
import hashlib
import json
import os
import re
import sys
import time
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from typing import Any, Callable, Iterable


VALID_STATUSES = {
    "represented-unchanged",
    "new",
    "changed",
    "uncertain",
    "skipped",
}
VALID_SCOPES = {"workspace-full", "root-full", "named-source"}
VALID_CLAIMS = {"none", "workspace-synced", "root-synced", "scoped-synced"}
VALID_PHASES = {"before", "after"}

BASELINE_FORMAT = "wiki-sync-baseline"
BASELINE_VERSION = 1
BASELINE_DIR_RELATIVE = "Archive/Historical/Evidence/Wiki Syncs"
BASELINE_FILENAME = "1.) current-baseline.json"
LEGACY_BASELINE_FILENAME = "current-baseline.json"
BASELINE_RELATIVE_PATH = f"{BASELINE_DIR_RELATIVE}/{BASELINE_FILENAME}"
LEGACY_BASELINE_RELATIVE_PATH = f"{BASELINE_DIR_RELATIVE}/{LEGACY_BASELINE_FILENAME}"
BASELINE_CANDIDATE_PREFIX = ".current-baseline.candidate."
BASELINE_LOCK_FILENAME = ".current-baseline.lock"
DEFAULT_SCHEMA_RELATIVE_PATH = "wiki/wiki-schema.md"
DEFAULT_CONTRACT_RELATIVE_PATH = "wiki/coverage-contract.json"


class ContractError(ValueError):
    """Raised when reconciliation or baseline inputs are invalid or unsafe."""


@dataclass(frozen=True)
class SourceIdentity:
    identity: str
    root_id: str
    path: str
    mode: str


def _load_json(path: Path, label: str) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ContractError(f"cannot read {label} JSON at {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ContractError(f"{label} must be a JSON object")
    return data


def _require_string(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ContractError(f"{label} must be a non-empty string")
    return value.strip()


def _string_list(value: Any, label: str) -> list[str]:
    if value is None:
        return []
    if not isinstance(value, list) or any(not isinstance(item, str) for item in value):
        raise ContractError(f"{label} must be a list of strings")
    return value


def _glob_list(value: Any, label: str) -> list[str]:
    patterns = _string_list(value, label)
    for pattern in patterns:
        normalized = pattern.replace("\\", "/")
        pure = PurePosixPath(normalized)
        if pure.is_absolute() or pure.drive or ".." in pure.parts:
            raise ContractError(f"{label} contains an unsafe pattern: {pattern}")
    return patterns


def _normalize_relative(raw: str, label: str) -> str:
    value = raw.strip().replace("\\", "/")
    if not value:
        raise ContractError(f"{label} contains an empty path")
    if "://" in value:
        raise ContractError(f"{label} must be a workspace-relative path, not a URL: {raw}")
    pure = PurePosixPath(value)
    if pure.is_absolute() or pure.drive or ".." in pure.parts:
        raise ContractError(f"{label} escapes the workspace: {raw}")
    normalized = pure.as_posix()
    while normalized.startswith("./"):
        normalized = normalized[2:]
    if not normalized or normalized == ".":
        raise ContractError(f"{label} resolves to an empty path")
    return normalized


def _path_key(path: str, case_sensitive: bool) -> str:
    return path if case_sensitive else path.casefold()


def _is_excluded_baseline_path(relative_path: str) -> bool:
    """Return True when a workspace-relative path is inside the durable baseline directory."""
    normalized = relative_path.strip().replace("\\", "/").lstrip("./").rstrip("/")
    target = BASELINE_DIR_RELATIVE.casefold()
    candidate = normalized.casefold()
    return candidate == target or candidate.startswith(target + "/")


def _matches(path: str, patterns: Iterable[str], case_sensitive: bool) -> bool:
    candidate = path if case_sensitive else path.casefold()
    for raw_pattern in patterns:
        pattern = raw_pattern.replace("\\", "/")
        if not case_sensitive:
            pattern = pattern.casefold()
        if fnmatch.fnmatchcase(candidate, pattern) or PurePosixPath(candidate).match(pattern):
            return True
        prefix = pattern.removesuffix("/**").rstrip("/")
        if prefix != pattern and (candidate == prefix or candidate.startswith(prefix + "/")):
            return True
    return False


def _matches_any_scope(
    workspace_relative: str,
    root_relative: str,
    patterns: Iterable[str],
    case_sensitive: bool,
) -> bool:
    return _matches(workspace_relative, patterns, case_sensitive) or _matches(
        root_relative, patterns, case_sensitive
    )


def _has_nested_marker(directory: Path, markers: set[str]) -> bool:
    try:
        return any(entry.name in markers for entry in directory.iterdir())
    except OSError as exc:
        raise ContractError(f"cannot inspect nested-workspace markers in {directory}: {exc}") from exc


def _iter_files(
    workspace: Path,
    root: Path,
    markers: set[str],
    excludes: list[str],
    case_sensitive: bool,
    *,
    filter_root: Path | None = None,
) -> Iterable[Path]:
    effective_root = filter_root or root
    pending = [root]
    while pending:
        current = pending.pop()
        try:
            entries = sorted(current.iterdir(), key=lambda item: item.name.casefold())
        except OSError as exc:
            raise ContractError(f"cannot enumerate source directory {current}: {exc}") from exc
        for entry in entries:
            relative = entry.relative_to(workspace).as_posix()
            root_local = entry.relative_to(effective_root).as_posix()
            if _is_excluded_baseline_path(relative):
                continue
            if _matches_any_scope(relative, root_local, excludes, case_sensitive):
                continue
            if entry.is_symlink():
                raise ContractError(f"source enumeration refuses symbolic link: {relative}")
            if entry.is_dir():
                if entry != root and _has_nested_marker(entry, markers):
                    continue
                pending.append(entry)
            elif entry.is_file():
                yield entry


def _load_contract(workspace: Path, contract_path: Path) -> dict[str, Any]:
    contract = _load_json(contract_path, "coverage contract")
    if contract.get("version") != 1:
        raise ContractError("coverage contract version must be 1")
    roots = contract.get("source_roots")
    if not isinstance(roots, list) or not roots:
        raise ContractError("coverage contract source_roots must be a non-empty list")
    seen: set[str] = set()
    for index, root in enumerate(roots):
        if not isinstance(root, dict):
            raise ContractError(f"source_roots[{index}] must be an object")
        root_id = _require_string(root.get("id"), f"source_roots[{index}].id")
        if root_id in seen:
            raise ContractError(f"duplicate source root id: {root_id}")
        seen.add(root_id)
        relative = _normalize_relative(
            _require_string(root.get("path"), f"source_roots[{index}].path"),
            f"source_roots[{index}].path",
        )
        resolved = (workspace / relative).resolve()
        if workspace not in resolved.parents and resolved != workspace:
            raise ContractError(f"source root escapes workspace: {relative}")
        if not resolved.is_dir():
            raise ContractError(f"source root is missing or not a directory: {relative}")
        mode = root.get("identity_mode")
        if mode not in {"file", "immediate-directory"}:
            raise ContractError(
                f"source_roots[{index}].identity_mode must be file or immediate-directory"
            )
        _glob_list(root.get("include", ["**/*"]), f"source_roots[{index}].include")
        _glob_list(root.get("exclude", []), f"source_roots[{index}].exclude")
    wiki = contract.get("wiki")
    if not isinstance(wiki, dict):
        raise ContractError("coverage contract wiki must be an object")
    wiki_relative = _normalize_relative(_require_string(wiki.get("path"), "wiki.path"), "wiki.path")
    wiki_path = (workspace / wiki_relative).resolve()
    if workspace not in wiki_path.parents or not wiki_path.is_dir():
        raise ContractError(f"wiki path is missing or escapes workspace: {wiki_relative}")
    _require_string(wiki.get("provenance_field"), "wiki.provenance_field")
    _glob_list(wiki.get("page_globs", ["**/*.md"]), "wiki.page_globs")
    _glob_list(wiki.get("exclude", []), "wiki.exclude")
    _string_list(contract.get("nested_workspace_markers", []), "nested_workspace_markers")
    _string_list(contract.get("allowed_skip_reasons", []), "allowed_skip_reasons")
    if not isinstance(contract.get("case_sensitive_paths", True), bool):
        raise ContractError("case_sensitive_paths must be a boolean")
    return contract


def enumerate_identities(workspace: Path, contract: dict[str, Any]) -> list[SourceIdentity]:
    markers = set(contract.get("nested_workspace_markers", []))
    case_sensitive = contract.get("case_sensitive_paths", True)
    identities: list[SourceIdentity] = []
    for root in contract["source_roots"]:
        root_id = root["id"]
        root_relative = _normalize_relative(root["path"], f"source root {root_id}")
        root_path = (workspace / root_relative).resolve()
        includes = _glob_list(root.get("include", ["**/*"]), f"source root {root_id} include")
        excludes = _glob_list(root.get("exclude", []), f"source root {root_id} exclude")
        mode = root["identity_mode"]
        if mode == "file":
            for source in _iter_files(
                workspace,
                root_path,
                markers,
                excludes,
                case_sensitive,
                filter_root=root_path,
            ):
                relative = source.relative_to(workspace).as_posix()
                root_local = source.relative_to(root_path).as_posix()
                if not _matches(root_local, includes, case_sensitive):
                    continue
                identities.append(SourceIdentity(f"{root_id}:{relative}", root_id, relative, mode))
        else:
            try:
                children = sorted(root_path.iterdir(), key=lambda item: item.name.casefold())
            except OSError as exc:
                raise ContractError(f"cannot enumerate source root {root_relative}: {exc}") from exc
            for child in children:
                if child.is_symlink():
                    raise ContractError(
                        f"source enumeration refuses symbolic link: "
                        f"{child.relative_to(workspace).as_posix()}"
                    )
                if not child.is_dir() or _has_nested_marker(child, markers):
                    continue
                relative = child.relative_to(workspace).as_posix()
                root_local = child.relative_to(root_path).as_posix()
                if _is_excluded_baseline_path(relative):
                    continue
                if _matches_any_scope(relative, root_local, excludes, case_sensitive):
                    continue
                if not _matches(child.name, includes, case_sensitive):
                    continue
                identities.append(SourceIdentity(f"{root_id}:{relative}", root_id, relative, mode))
    identities.sort(key=lambda item: item.identity.casefold())
    keys: set[str] = set()
    for item in identities:
        key = _path_key(item.identity, case_sensitive)
        if key in keys:
            raise ContractError(f"duplicate normalized source identity: {item.identity}")
        keys.add(key)
    return identities


def _parse_inline_value(raw: str, page: Path, field: str) -> list[str]:
    value = raw.strip()
    if not value:
        return []
    parsed: Any
    try:
        parsed = json.loads(value)
    except json.JSONDecodeError:
        try:
            parsed = ast.literal_eval(value)
        except (ValueError, SyntaxError) as exc:
            if value.startswith(("'", '"')):
                raise ContractError(f"cannot parse {field} in {page}: {exc}") from exc
            parsed = value
    if isinstance(parsed, str):
        return [parsed]
    if not isinstance(parsed, list) or any(not isinstance(item, str) for item in parsed):
        raise ContractError(f"{field} in {page} must be a string or list of strings")
    return parsed


def _frontmatter_values(page: Path, field: str) -> list[str]:
    try:
        lines = page.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeError) as exc:
        raise ContractError(f"cannot read wiki page {page}: {exc}") from exc
    if not lines or lines[0].strip() != "---":
        return []
    try:
        end = next(index for index, line in enumerate(lines[1:], 1) if line.strip() == "---")
    except StopIteration as exc:
        raise ContractError(f"unterminated frontmatter in {page}") from exc
    prefix = field + ":"
    for index in range(1, end):
        line = lines[index]
        if not line.startswith(prefix):
            continue
        remainder = line[len(prefix) :].strip()
        if remainder:
            return _parse_inline_value(remainder, page, field)
        values: list[str] = []
        for child in lines[index + 1 : end]:
            stripped = child.strip()
            if not stripped or stripped.startswith("#"):
                continue
            if not child.startswith((" ", "\t")):
                break
            if not stripped.startswith("-"):
                raise ContractError(f"unexpected line in {field} list in {page}: {stripped}")
            values.extend(_parse_inline_value(stripped[1:].strip(), page, field))
        return values
    return []


def page_provenance(workspace: Path, contract: dict[str, Any]) -> dict[str, list[str]]:
    """Map each workspace-relative wiki page to its normalized provenance paths."""
    wiki = contract["wiki"]
    wiki_relative = _normalize_relative(wiki["path"], "wiki.path")
    wiki_path = (workspace / wiki_relative).resolve()
    globs = _glob_list(wiki.get("page_globs", ["**/*.md"]), "wiki.page_globs")
    excludes = _glob_list(wiki.get("exclude", []), "wiki.exclude")
    case_sensitive = contract.get("case_sensitive_paths", True)
    pages: dict[str, Path] = {}
    for pattern in globs:
        for page in wiki_path.glob(pattern):
            if not page.is_file():
                continue
            if page.is_symlink():
                raise ContractError(f"provenance extraction refuses symbolic link: {page}")
            relative = page.relative_to(wiki_path).as_posix()
            if _matches(relative, excludes, case_sensitive):
                continue
            pages[f"{wiki_relative}/{relative}"] = page
    field = wiki["provenance_field"]
    result: dict[str, list[str]] = {}
    for relative in sorted(pages, key=str.casefold):
        values: list[str] = []
        for raw in _frontmatter_values(pages[relative], field):
            try:
                values.append(_normalize_relative(raw, f"{field} in {pages[relative]}"))
            except ContractError:
                if "://" not in raw:
                    raise
                values.append(raw)  # URLs are kept so a web-sourced page is never retired.
        result[relative] = values
    return result


def _replace_with_retry(source: Path, target: Path, attempts: int = 5) -> None:
    """os.replace, retried briefly: Windows can hold a just-written file open for a moment."""
    for attempt in range(attempts):
        try:
            os.replace(source, target)
            return
        except PermissionError:
            if attempt == attempts - 1:
                raise
            time.sleep(0.05 * (attempt + 1))


def collect_provenance(workspace: Path, contract: dict[str, Any]) -> list[str]:
    pages = page_provenance(workspace, contract)
    values = {path for paths in pages.values() for path in paths if "://" not in path}
    return sorted(values, key=str.casefold)


def _identity_for_path(
    path: str,
    identities: list[SourceIdentity],
    case_sensitive: bool,
) -> str | None:
    path_key = _path_key(path, case_sensitive)
    for item in identities:
        item_key = _path_key(item.path, case_sensitive)
        if item.mode == "file" and path_key == item_key:
            return item.identity
        if item.mode == "immediate-directory" and (
            path_key == item_key or path_key.startswith(item_key + "/")
        ):
            return item.identity
    return None


def _declared_root_for_path(path: str, contract: dict[str, Any]) -> str | None:
    if _is_excluded_baseline_path(path):
        return None
    case_sensitive = contract.get("case_sensitive_paths", True)
    key = _path_key(path, case_sensitive)
    for root in contract["source_roots"]:
        root_path = _normalize_relative(root["path"], f"source root {root['id']}")
        root_key = _path_key(root_path, case_sensitive)
        if key == root_key or key.startswith(root_key + "/"):
            return root["id"]
    return None


def build_inventory(workspace: Path, contract: dict[str, Any]) -> dict[str, Any]:
    identities = enumerate_identities(workspace, contract)
    provenance = collect_provenance(workspace, contract)
    case_sensitive = contract.get("case_sensitive_paths", True)
    represented: dict[str, list[str]] = {item.identity: [] for item in identities}
    stale: list[str] = []
    ignored: list[str] = []
    for path in provenance:
        if _is_excluded_baseline_path(path):
            ignored.append(path)
            continue
        identity = _identity_for_path(path, identities, case_sensitive)
        if identity:
            represented[identity].append(path)
        elif _declared_root_for_path(path, contract):
            stale.append(path)
        else:
            ignored.append(path)
    return {
        "version": 1,
        "eligible": [item.__dict__ for item in identities],
        "represented": {key: value for key, value in represented.items() if value},
        "stale_provenance": sorted(stale, key=str.casefold),
        "out_of_contract_provenance": sorted(ignored, key=str.casefold),
    }


def _scope_identities(
    inventory: dict[str, Any],
    scope: str,
    root_id: str | None,
    source_ids: list[str],
) -> list[str]:
    all_items = inventory["eligible"]
    all_ids = {item["identity"] for item in all_items}
    if scope == "workspace-full":
        if root_id or source_ids:
            raise ContractError("workspace-full does not accept --root-id or --source-id")
        return sorted(all_ids, key=str.casefold)
    if scope == "root-full":
        if not root_id or source_ids:
            raise ContractError("root-full requires exactly one --root-id and no --source-id")
        selected = [item["identity"] for item in all_items if item["root_id"] == root_id]
        if not selected:
            raise ContractError(f"root-full selected no eligible identities for root: {root_id}")
        return sorted(selected, key=str.casefold)
    if root_id or not source_ids:
        raise ContractError("named-source requires one or more --source-id and no --root-id")
    unknown = sorted(set(source_ids) - all_ids, key=str.casefold)
    if unknown:
        raise ContractError(f"named-source contains unknown identities: {', '.join(unknown)}")
    return sorted(set(source_ids), key=str.casefold)


def reconcile(
    workspace: Path,
    contract: dict[str, Any],
    manifest: dict[str, Any],
    scope: str,
    root_id: str | None,
    source_ids: list[str],
    claim: str,
    phase: str = "before",
) -> tuple[dict[str, Any], bool]:
    if scope not in VALID_SCOPES:
        raise ContractError(f"invalid scope: {scope}")
    if claim not in VALID_CLAIMS:
        raise ContractError(f"invalid claim: {claim}")
    if phase not in VALID_PHASES:
        raise ContractError(f"invalid phase: {phase}")
    if manifest.get("version") != 1 or not isinstance(manifest.get("entries"), list):
        raise ContractError("manifest must have version 1 and an entries list")
    inventory = build_inventory(workspace, contract)
    required = _scope_identities(inventory, scope, root_id, source_ids)
    represented = inventory["represented"]
    allowed_skips = set(contract.get("allowed_skip_reasons", []))
    entries: dict[str, dict[str, Any]] = {}
    errors: list[str] = []
    for index, entry in enumerate(manifest["entries"]):
        if not isinstance(entry, dict):
            raise ContractError(f"manifest entries[{index}] must be an object")
        identity = _require_string(entry.get("identity"), f"manifest entries[{index}].identity")
        if identity in entries:
            errors.append(f"duplicate manifest identity: {identity}")
            continue
        status = entry.get("status")
        if status not in VALID_STATUSES:
            errors.append(f"invalid status for {identity}: {status}")
        previous_paths = _string_list(entry.get("previous_paths", []), f"{identity}.previous_paths")
        normalized_previous = [
            _normalize_relative(path, f"{identity}.previous_paths") for path in previous_paths
        ]
        normalized = dict(entry)
        normalized["previous_paths"] = normalized_previous
        entries[identity] = normalized
        if status == "skipped":
            reason = entry.get("skip_reason")
            if reason not in allowed_skips:
                errors.append(f"invalid or missing skip_reason for {identity}: {reason}")
        elif entry.get("skip_reason") is not None:
            errors.append(f"skip_reason is only valid for skipped identity: {identity}")
    omissions = sorted(set(required) - set(entries), key=str.casefold)
    extras = sorted(set(entries) - set(required), key=str.casefold)
    if extras:
        errors.append("manifest contains identities outside the selected scope: " + ", ".join(extras))
    explained_previous: dict[str, str] = {}
    for identity, entry in entries.items():
        for previous in entry.get("previous_paths", []):
            if previous in explained_previous:
                errors.append(
                    f"previous provenance path {previous} is claimed by both "
                    f"{explained_previous[previous]} and {identity}"
                )
            explained_previous[previous] = identity
        status = entry.get("status")
        is_represented = identity in represented
        has_previous = bool(entry.get("previous_paths"))
        if status == "represented-unchanged" and not is_represented:
            errors.append(f"represented-unchanged identity lacks current provenance: {identity}")
        if status == "new":
            if has_previous:
                errors.append(f"new identity cannot declare previous provenance: {identity}")
            if phase == "before" and is_represented:
                errors.append(f"new identity already has current provenance: {identity}")
            if phase == "after" and not is_represented:
                errors.append(f"new identity lacks synthesized current provenance: {identity}")
        if status == "changed":
            if phase == "before" and not (is_represented or has_previous):
                errors.append(f"changed identity has neither current nor previous provenance: {identity}")
            if phase == "after" and not is_represented:
                errors.append(f"changed identity lacks repaired current provenance: {identity}")
    all_stale = set(inventory["stale_provenance"])
    if scope == "workspace-full":
        stale = all_stale
    elif scope == "root-full":
        stale = {
            path for path in all_stale if _declared_root_for_path(path, contract) == root_id
        }
    else:
        stale = all_stale & set(explained_previous)
    out_of_scope_stale = sorted(all_stale - stale, key=str.casefold)
    explained_stale = sorted(stale & set(explained_previous), key=str.casefold)
    unexplained_stale = sorted(stale - set(explained_previous), key=str.casefold)
    # Retirement candidates: pages whose every provenance path is unexplained stale.
    # Fail safe: a path counts as dead only if no move claims it under the contract's
    # case rule and nothing exists on disk at it or at it minus a "# comment" tail
    # (catches case-only differences and trailing YAML comments).
    case_sensitive = contract.get("case_sensitive_paths", True)
    moved = {_path_key(path, case_sensitive) for path in explained_previous}
    dead = {
        path
        for path in unexplained_stale
        if all(
            _path_key(form, case_sensitive) not in moved and not (workspace / form).exists()
            for form in (path, re.sub(r"\s+#.*$", "", path))
        )
    }
    retirable_pages = [
        page
        for page, paths in page_provenance(workspace, contract).items()
        if paths and set(paths) <= dead
    ]
    unused_previous = sorted(set(explained_previous) - stale, key=str.casefold)
    if phase == "before" and unused_previous:
        errors.append("previous_paths are not stale provenance: " + ", ".join(unused_previous))
    unrepaired_stale = sorted(stale, key=str.casefold) if phase == "after" else []
    statuses = {identity: entries[identity].get("status") for identity in required if identity in entries}
    uncertain = sorted(
        [identity for identity, status in statuses.items() if status == "uncertain"],
        key=str.casefold,
    )
    skipped = sorted(
        [identity for identity, status in statuses.items() if status == "skipped"],
        key=str.casefold,
    )
    coverage_complete = not omissions and not unexplained_stale and not unrepaired_stale and not errors
    claim_errors: list[str] = []
    if claim != "none" and phase != "after":
        claim_errors.append("a synchronized status claim is valid only in the after phase")
    if claim == "workspace-synced" and scope != "workspace-full":
        claim_errors.append("workspace-synced claim requires workspace-full scope")
    if claim == "root-synced" and scope != "root-full":
        claim_errors.append("root-synced claim requires root-full scope")
    if claim == "scoped-synced" and scope != "named-source":
        claim_errors.append("scoped-synced claim requires named-source scope")
    if claim != "none" and (uncertain or skipped):
        claim_errors.append("a synchronized status claim requires zero uncertain and zero skipped identities")
    if claim != "none" and not coverage_complete:
        claim_errors.append("a synchronized status claim requires complete reconciliation")
    failed = not coverage_complete or bool(claim_errors)
    result = {
        "version": 1,
        "phase": phase,
        "scope": scope,
        "claim": claim,
        "eligible_count": len(required),
        "classified_count": len(set(required) & set(entries)),
        "status_counts": {
            status: sum(1 for value in statuses.values() if value == status)
            for status in sorted(VALID_STATUSES)
        },
        "omissions": omissions,
        "unexplained_stale_provenance": unexplained_stale,
        "explained_stale_provenance": explained_stale if phase == "before" else [],
        "unrepaired_stale_provenance": unrepaired_stale,
        "out_of_scope_stale_provenance": out_of_scope_stale,
        "retirable_pages": retirable_pages,
        "uncertain": uncertain,
        "skipped": skipped,
        "errors": errors,
        "claim_errors": claim_errors,
        "coverage_complete": coverage_complete,
        "claim_allowed": claim != "none" and not failed,
    }
    return result, failed


# ---------------------------------------------------------------------------
# Durable Baseline Retention, Validation, Comparison, Staging, and Recovery
# ---------------------------------------------------------------------------


def _is_sha256_hex(value: Any) -> bool:
    return (
        isinstance(value, str)
        and len(value) == 64
        and all(ch in "0123456789abcdef" for ch in value)
    )


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_json(data: Any) -> str:
    serialized = json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return _sha256_bytes(serialized.encode("utf-8"))


def _workspace_identity(workspace: Path, case_sensitive: bool = True) -> dict[str, str]:
    resolved = workspace.resolve()
    posix_path = resolved.as_posix()
    key = posix_path if case_sensitive else posix_path.casefold()
    return {
        "name": resolved.name,
        "resolved_path": posix_path,
        "workspace_id": _sha256_bytes(key.encode("utf-8")),
    }


def _resolve_baseline_path(workspace: Path, baseline_override: Path | str | None = None) -> Path:
    resolved_ws = workspace.resolve()
    if baseline_override is None:
        target = (resolved_ws / BASELINE_RELATIVE_PATH).resolve()
    else:
        raw = Path(baseline_override)
        target = (raw if raw.is_absolute() else (resolved_ws / raw)).resolve()
    if resolved_ws not in target.parents:
        raise ContractError(f"baseline path escapes workspace: {target}")
    return target


def _resolve_baseline_authority_paths(
    workspace: Path,
    baseline_override: Path | str | None = None,
) -> tuple[Path, Path | None]:
    """Return (canonical_target_path, legacy_unnumbered_path_or_None)."""
    resolved_ws = workspace.resolve()
    canonical_default = (resolved_ws / BASELINE_RELATIVE_PATH).resolve()
    legacy_default = (resolved_ws / LEGACY_BASELINE_RELATIVE_PATH).resolve()
    if baseline_override is None:
        return canonical_default, legacy_default
    target = _resolve_baseline_path(resolved_ws, baseline_override)
    if target == canonical_default or target == legacy_default:
        return canonical_default, legacy_default
    return target, None


def _is_policy_covered_file(
    workspace: Path,
    contract: dict[str, Any],
    raw_path: str,
) -> bool:
    """Return True iff raw_path is an eligible policy-covered file or bundle member under contract."""
    resolved_ws = workspace.resolve()
    norm_path = _normalize_relative(raw_path, "source path")
    if _is_excluded_baseline_path(norm_path):
        return False
    root_id = _declared_root_for_path(norm_path, contract)
    if root_id is None:
        return False
    case_sensitive = bool(contract.get("case_sensitive_paths", True))
    markers = set(contract.get("nested_workspace_markers", []))
    root_by_id = {root["id"]: root for root in contract["source_roots"]}
    root_cfg = root_by_id[root_id]
    root_rel = _normalize_relative(root_cfg["path"], f"source root {root_id}")
    if norm_path == root_rel:
        return False
    root_path = (resolved_ws / root_rel).resolve()
    root_local = norm_path[len(root_rel) :].lstrip("/")
    if not root_local:
        return False
    includes = _glob_list(root_cfg.get("include", ["**/*"]), f"source root {root_id} include")
    excludes = _glob_list(root_cfg.get("exclude", []), f"source root {root_id} exclude")
    if _matches_any_scope(norm_path, root_local, excludes, case_sensitive):
        return False

    parts = PurePosixPath(root_local).parts
    for depth in range(1, len(parts)):
        sub_local = "/".join(parts[:depth])
        sub_rel = f"{root_rel}/{sub_local}"
        if _is_excluded_baseline_path(sub_rel):
            return False
        if _matches_any_scope(sub_rel, sub_local, excludes, case_sensitive):
            return False
        cand_dir = root_path / sub_local
        if cand_dir.is_dir() and _has_nested_marker(cand_dir, markers):
            return False

    mode = root_cfg["identity_mode"]
    if mode == "file":
        return _matches(root_local, includes, case_sensitive)
    # immediate-directory bundle mode: file must be inside an included immediate child directory
    if len(parts) < 2:
        return False
    bundle_name = parts[0]
    return _matches(bundle_name, includes, case_sensitive)


def _canonical_policy_object(contract: dict[str, Any]) -> dict[str, Any]:
    roots: list[dict[str, Any]] = []
    for root in contract["source_roots"]:
        roots.append(
            {
                "id": root["id"],
                "path": _normalize_relative(root["path"], f"source root {root['id']}"),
                "identity_mode": root["identity_mode"],
                "include": list(root.get("include", ["**/*"])),
                "exclude": list(root.get("exclude", [])),
            }
        )
    wiki = contract["wiki"]
    return {
        "version": contract["version"],
        "case_sensitive_paths": bool(contract.get("case_sensitive_paths", True)),
        "nested_workspace_markers": list(contract.get("nested_workspace_markers", [])),
        "allowed_skip_reasons": list(contract.get("allowed_skip_reasons", [])),
        "source_roots": roots,
        "wiki": {
            "path": _normalize_relative(wiki["path"], "wiki.path"),
            "page_globs": list(wiki.get("page_globs", ["**/*.md"])),
            "exclude": list(wiki.get("exclude", [])),
            "provenance_field": wiki["provenance_field"],
        },
    }


def _policy_metadata(
    workspace: Path,
    contract: dict[str, Any],
    *,
    contract_path: Path | None = None,
    schema_path: Path | None = None,
) -> dict[str, Any]:
    resolved_ws = workspace.resolve()
    wiki_rel = _normalize_relative(contract["wiki"]["path"], "wiki.path")
    if schema_path is None:
        schema_candidate = (resolved_ws / wiki_rel / "wiki-schema.md").resolve()
    else:
        schema_candidate = (
            schema_path if schema_path.is_absolute() else (resolved_ws / schema_path)
        ).resolve()
    if resolved_ws not in schema_candidate.parents:
        raise ContractError(f"schema path escapes workspace: {schema_candidate}")
    schema_rel = schema_candidate.relative_to(resolved_ws).as_posix()
    if schema_candidate.is_file():
        try:
            schema_text = schema_candidate.read_text(encoding="utf-8").replace("\r\n", "\n")
        except (OSError, UnicodeError) as exc:
            raise ContractError(f"cannot read wiki schema at {schema_candidate}: {exc}") from exc
        schema_sha256 = _sha256_bytes(schema_text.encode("utf-8"))
    else:
        schema_sha256 = "missing"

    if contract_path is not None:
        resolved_contract = (
            contract_path if contract_path.is_absolute() else (resolved_ws / contract_path)
        ).resolve()
        if resolved_ws not in resolved_contract.parents:
            raise ContractError(f"contract path escapes workspace: {resolved_contract}")
        contract_rel = resolved_contract.relative_to(resolved_ws).as_posix()
    else:
        contract_rel = DEFAULT_CONTRACT_RELATIVE_PATH

    canonical_policy = _canonical_policy_object(contract)
    source_policy_sha256 = _sha256_json(canonical_policy)
    return {
        "schema_path": schema_rel,
        "schema_sha256": schema_sha256,
        "contract_path": contract_rel,
        "source_policy_sha256": source_policy_sha256,
        "case_sensitive_paths": canonical_policy["case_sensitive_paths"],
        "nested_workspace_markers": canonical_policy["nested_workspace_markers"],
        "source_roots": canonical_policy["source_roots"],
    }


def _hash_bundle_members(
    workspace: Path,
    bundle_dir: Path,
    root_path: Path,
    markers: set[str],
    excludes: list[str],
    case_sensitive: bool,
) -> tuple[str, int, list[dict[str, Any]]]:
    members: list[dict[str, Any]] = []
    files = sorted(
        _iter_files(
            workspace,
            bundle_dir,
            markers,
            excludes,
            case_sensitive,
            filter_root=root_path,
        ),
        key=lambda item: item.relative_to(workspace).as_posix().casefold(),
    )
    digest = hashlib.sha256()
    total_size = 0
    for member in files:
        rel = member.relative_to(workspace).as_posix()
        try:
            raw = member.read_bytes()
        except OSError as exc:
            raise ContractError(f"cannot read source bundle member {rel}: {exc}") from exc
        file_sha = _sha256_bytes(raw)
        size = len(raw)
        total_size += size
        members.append({"path": rel, "sha256": file_sha, "size": size})
        digest.update(f"{rel}\0{file_sha}\0{size}\n".encode("utf-8"))
    return digest.hexdigest(), total_size, members


def _snapshot_identities(
    workspace: Path,
    contract: dict[str, Any],
    inventory: dict[str, Any] | None = None,
) -> dict[str, dict[str, Any]]:
    resolved_ws = workspace.resolve()
    inv = inventory or build_inventory(resolved_ws, contract)
    represented = inv["represented"]
    markers = set(contract.get("nested_workspace_markers", []))
    case_sensitive = contract.get("case_sensitive_paths", True)
    root_configs = {root["id"]: root for root in contract["source_roots"]}
    records: dict[str, dict[str, Any]] = {}
    for item in inv["eligible"]:
        identity = item["identity"]
        root_id = item["root_id"]
        rel_path = item["path"]
        mode = item["mode"]
        root_cfg = root_configs[root_id]
        root_path = (
            resolved_ws / _normalize_relative(root_cfg["path"], f"source root {root_id}")
        ).resolve()
        excludes = _glob_list(root_cfg.get("exclude", []), f"source root {root_id} exclude")
        target_path = (resolved_ws / rel_path).resolve()
        if mode == "file":
            try:
                raw = target_path.read_bytes()
            except OSError as exc:
                raise ContractError(f"cannot read source file {rel_path}: {exc}") from exc
            content_sha = _sha256_bytes(raw)
            size = len(raw)
            bundle_members: list[dict[str, Any]] = []
        else:
            content_sha, size, bundle_members = _hash_bundle_members(
                resolved_ws,
                target_path,
                root_path,
                markers,
                excludes,
                case_sensitive,
            )
        records[identity] = {
            "identity": identity,
            "root_id": root_id,
            "path": rel_path,
            "mode": mode,
            "content_sha256": content_sha,
            "size": size,
            "bundle_members": bundle_members,
            "represented_by": sorted(represented.get(identity, []), key=str.casefold),
        }
    return records


def _current_disk_baseline_token(
    workspace: Path,
    baseline_override: Path | str | None = None,
) -> dict[str, Any]:
    """Read the current on-disk baseline SHA-256 ('none' if absent) and sequence (0 if absent/unreadable)."""
    resolved_ws = workspace.resolve()
    canonical_path, legacy_path = _resolve_baseline_authority_paths(resolved_ws, baseline_override)
    if canonical_path.exists() and legacy_path is not None and legacy_path.exists():
        rel_can = canonical_path.relative_to(resolved_ws).as_posix()
        rel_leg = legacy_path.relative_to(resolved_ws).as_posix()
        raise ContractError(
            f"conflicting baseline authorities exist at both {rel_can} and legacy {rel_leg}; "
            "refusing to choose silently"
        )
    if canonical_path.exists():
        active_path = canonical_path
        legacy_active = False
    elif legacy_path is not None and legacy_path.exists():
        active_path = legacy_path
        legacy_active = True
    else:
        return {
            "exists": False,
            "sha256": "none",
            "sequence": 0,
            "active_path": canonical_path,
            "canonical_path": canonical_path,
            "legacy_path": legacy_path,
            "legacy_active": False,
        }
    if active_path.is_dir() or active_path.is_symlink():
        raise ContractError(f"baseline target path is not a regular file: {active_path}")
    try:
        raw_existing = active_path.read_bytes()
    except OSError as exc:
        raise ContractError(f"cannot read baseline file {active_path}: {exc}") from exc
    existing_sha256 = _sha256_bytes(raw_existing)
    existing_sequence = 0
    try:
        parsed_existing = json.loads(raw_existing.decode("utf-8"))
        if (
            isinstance(parsed_existing, dict)
            and isinstance(parsed_existing.get("baseline_sequence"), int)
            and not isinstance(parsed_existing.get("baseline_sequence"), bool)
            and parsed_existing["baseline_sequence"] > 0
        ):
            existing_sequence = parsed_existing["baseline_sequence"]
    except (UnicodeError, json.JSONDecodeError):
        existing_sequence = 0
    return {
        "exists": True,
        "sha256": existing_sha256,
        "sequence": existing_sequence,
        "active_path": active_path,
        "canonical_path": canonical_path,
        "legacy_path": legacy_path,
        "legacy_active": legacy_active,
    }


def _normalize_expected_parent_sha256(raw: Any, label: str) -> str:
    if not isinstance(raw, str):
        raise ContractError(f"{label} must be 'none' or a 64-hex SHA-256 string")
    normalized = raw.strip().lower()
    if normalized in {"none", "null", ""}:
        return "none"
    if not _is_sha256_hex(normalized):
        raise ContractError(f"{label} must be 'none' or a 64-hex SHA-256 string, got {raw!r}")
    return normalized


def _normalize_expected_sequence(raw: Any, label: str) -> int:
    if not isinstance(raw, int) or isinstance(raw, bool) or raw < 0:
        raise ContractError(f"{label} must be a non-negative integer, got {raw!r}")
    return raw


def _is_pid_alive(pid: int) -> bool:
    """Return True if a process with the given PID is currently alive on the host OS."""
    if not isinstance(pid, int) or isinstance(pid, bool) or pid <= 0:
        return False
    if pid == os.getpid():
        return True
    if os.name == "nt":
        import ctypes
        from ctypes import wintypes

        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
        kernel32.OpenProcess.restype = wintypes.HANDLE
        kernel32.GetExitCodeProcess.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD)]
        kernel32.GetExitCodeProcess.restype = wintypes.BOOL
        kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
        kernel32.CloseHandle.restype = wintypes.BOOL

        process_query_limited_information = 0x1000
        error_access_denied = 5
        still_active = 259
        handle = kernel32.OpenProcess(process_query_limited_information, False, pid)
        if not handle:
            return ctypes.get_last_error() == error_access_denied
        try:
            exit_code = wintypes.DWORD()
            if not kernel32.GetExitCodeProcess(handle, ctypes.byref(exit_code)):
                return True
            return int(exit_code.value) == still_active
        finally:
            kernel32.CloseHandle(handle)
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    except OSError:
        return False


def _candidate_pid(filename: str) -> int | None:
    if not (filename.startswith(BASELINE_CANDIDATE_PREFIX) and filename.endswith(".tmp")):
        return None
    stem = filename[len(BASELINE_CANDIDATE_PREFIX) : -len(".tmp")]
    pid_part = stem.split("-", 1)[0]
    if pid_part.isdigit():
        return int(pid_part)
    return None


def _inspect_publisher_lock(lock_path: Path) -> dict[str, Any]:
    """Inspect .current-baseline.lock and determine whether an active publisher holds it."""
    if not lock_path.exists():
        return {
            "exists": False,
            "active": False,
            "pid": None,
            "candidate_name": None,
            "reason": "no_lock",
        }
    try:
        raw_text = lock_path.read_text(encoding="utf-8").strip()
    except OSError:
        return {
            "exists": True,
            "active": True,
            "pid": None,
            "candidate_name": None,
            "reason": "lock_unreadable_assumed_active",
        }
    if not raw_text:
        return {
            "exists": True,
            "active": True,
            "pid": None,
            "candidate_name": None,
            "reason": "lock_initializing",
        }
    pid: int | None = None
    candidate_name: str | None = None
    try:
        parsed = json.loads(raw_text)
        if isinstance(parsed, dict):
            raw_pid = parsed.get("pid")
            if isinstance(raw_pid, int) and not isinstance(raw_pid, bool):
                pid = raw_pid
            raw_cand = parsed.get("candidate_name")
            if isinstance(raw_cand, str) and raw_cand.strip():
                candidate_name = raw_cand.strip()
        elif isinstance(parsed, int) and not isinstance(parsed, bool):
            pid = parsed
    except json.JSONDecodeError:
        first_line = raw_text.splitlines()[0].strip()
        if first_line.isdigit():
            pid = int(first_line)

    if pid is not None and _is_pid_alive(pid):
        return {
            "exists": True,
            "active": True,
            "pid": pid,
            "candidate_name": candidate_name,
            "reason": f"publisher_pid_{pid}_alive",
        }
    return {
        "exists": True,
        "active": False,
        "pid": pid,
        "candidate_name": candidate_name,
        "reason": f"publisher_pid_{pid}_dead_or_unowned",
    }


def capture_source_state(
    workspace: Path,
    contract: dict[str, Any],
    *,
    baseline_override: Path | str | None = None,
) -> dict[str, Any]:
    """Capture read-only policy-covered file and identity hashes across all declared source roots."""
    resolved_ws = workspace.resolve()
    case_sensitive = contract.get("case_sensitive_paths", True)
    identities = _snapshot_identities(resolved_ws, contract)
    files: dict[str, dict[str, Any]] = {}
    for record in identities.values():
        if record["mode"] == "file":
            files[record["path"]] = {
                "sha256": record["content_sha256"],
                "size": record["size"],
            }
        else:
            for member in record.get("bundle_members", []):
                files[member["path"]] = {
                    "sha256": member["sha256"],
                    "size": member["size"],
                }
    sorted_files = {key: files[key] for key in sorted(files, key=str.casefold)}
    disk_token = _current_disk_baseline_token(resolved_ws, baseline_override)
    return {
        "version": 1,
        "workspace": _workspace_identity(resolved_ws, case_sensitive),
        "excluded_baseline_dir": BASELINE_DIR_RELATIVE,
        "parent_baseline_sha256": disk_token["sha256"],
        "parent_baseline_sequence": disk_token["sequence"],
        "identity_count": len(identities),
        "file_count": len(sorted_files),
        "files_sha256": _sha256_json(sorted_files),
        "files": sorted_files,
        "identities": identities,
    }


def _identity_source_signature(record: dict[str, Any]) -> dict[str, Any]:
    return {
        "root_id": record.get("root_id"),
        "path": record.get("path"),
        "mode": record.get("mode"),
        "content_sha256": record.get("content_sha256"),
        "size": record.get("size"),
        "bundle_members": record.get("bundle_members", []),
    }


def verify_source_immutability(
    before_state: dict[str, Any],
    after_state: dict[str, Any],
) -> dict[str, Any]:
    """Compare two source-state snapshots and report any mutations outside the excluded baseline directory."""
    if not isinstance(before_state, dict) or not isinstance(after_state, dict):
        raise ContractError("source-state snapshots must be JSON objects")
    before_files = before_state.get("files")
    after_files = after_state.get("files")
    if not isinstance(before_files, dict) or not isinstance(after_files, dict):
        raise ContractError("source-state snapshots must contain a files mapping")
    before_ws = before_state.get("workspace")
    after_ws = after_state.get("workspace")
    if isinstance(before_ws, dict) and isinstance(after_ws, dict):
        if before_ws.get("workspace_id") != after_ws.get("workspace_id"):
            raise ContractError("before and after source-state snapshots belong to different workspaces")
    for label, state_obj, files_map in (("before", before_state, before_files), ("after", after_state, after_files)):
        for rel_path, meta in files_map.items():
            if (
                not isinstance(rel_path, str)
                or not isinstance(meta, dict)
                or not _is_sha256_hex(meta.get("sha256"))
                or not isinstance(meta.get("size"), int)
                or isinstance(meta.get("size"), bool)
                or meta.get("size", -1) < 0
            ):
                raise ContractError(f"{label} source-state snapshot has malformed file entry for {rel_path!r}")
        if "file_count" in state_obj and state_obj.get("file_count") != len(files_map):
            raise ContractError(f"{label} source-state snapshot file_count does not match files mapping")
        if "files_sha256" in state_obj:
            sorted_map = {key: files_map[key] for key in sorted(files_map, key=str.casefold)}
            if state_obj.get("files_sha256") != _sha256_json(sorted_map):
                raise ContractError(f"{label} source-state snapshot files_sha256 integrity check failed")

    before_filtered = {
        path: meta
        for path, meta in before_files.items()
        if not _is_excluded_baseline_path(path)
    }
    after_filtered = {
        path: meta
        for path, meta in after_files.items()
        if not _is_excluded_baseline_path(path)
    }
    added = sorted(set(after_filtered) - set(before_filtered), key=str.casefold)
    removed = sorted(set(before_filtered) - set(after_filtered), key=str.casefold)
    modified = sorted(
        [
            path
            for path in (set(before_filtered) & set(after_filtered))
            if before_filtered[path].get("sha256") != after_filtered[path].get("sha256")
            or before_filtered[path].get("size") != after_filtered[path].get("size")
        ],
        key=str.casefold,
    )

    added_identities: list[str] = []
    removed_identities: list[str] = []
    modified_identities: list[str] = []
    before_identities = before_state.get("identities")
    after_identities = after_state.get("identities")
    if before_identities is not None or after_identities is not None:
        if not isinstance(before_identities, dict) or not isinstance(after_identities, dict):
            raise ContractError("source-state snapshots must contain an identities mapping")
        added_identities = sorted(set(after_identities) - set(before_identities), key=str.casefold)
        removed_identities = sorted(set(before_identities) - set(after_identities), key=str.casefold)
        modified_identities = sorted(
            [
                ident
                for ident in (set(before_identities) & set(after_identities))
                if not isinstance(before_identities[ident], dict)
                or not isinstance(after_identities[ident], dict)
                or _identity_source_signature(before_identities[ident])
                != _identity_source_signature(after_identities[ident])
            ],
            key=str.casefold,
        )

    immutable = (
        not added
        and not removed
        and not modified
        and not added_identities
        and not removed_identities
        and not modified_identities
    )
    return {
        "version": 1,
        "immutable": immutable,
        "source_file_count": len(after_filtered),
        "added": added,
        "removed": removed,
        "modified": modified,
        "added_identities": added_identities,
        "removed_identities": removed_identities,
        "modified_identities": modified_identities,
    }


def validate_baseline_payload(
    payload: Any,
    workspace: Path,
    contract: dict[str, Any],
    *,
    contract_path: Path | None = None,
    schema_path: Path | None = None,
) -> tuple[str, bool, str]:
    """Validate a parsed baseline payload against the current workspace, schema, and coverage contract."""
    if not isinstance(payload, dict):
        return "corrupt", False, "baseline payload is not a JSON object"
    fmt = payload.get("format")
    version = payload.get("version")
    if fmt != BASELINE_FORMAT or version != BASELINE_VERSION:
        return (
            "incompatible",
            False,
            f"unsupported baseline format/version: {fmt!r}/{version!r}",
        )
    seq = payload.get("baseline_sequence")
    if not isinstance(seq, int) or isinstance(seq, bool) or seq < 1:
        return "corrupt", False, "baseline_sequence must be a positive integer"
    recorded_at = payload.get("recorded_at")
    if not isinstance(recorded_at, str) or not recorded_at.strip():
        return "corrupt", False, "recorded_at must be a non-empty timestamp string"

    ws_block = payload.get("workspace")
    if not isinstance(ws_block, dict):
        return "corrupt", False, "workspace metadata block is missing or malformed"
    ws_path = ws_block.get("resolved_path")
    ws_id = ws_block.get("workspace_id")
    if not isinstance(ws_path, str) or not ws_path.strip() or not _is_sha256_hex(ws_id):
        return "corrupt", False, "workspace metadata requires resolved_path and 64-hex workspace_id"

    policy_block = payload.get("policy")
    if not isinstance(policy_block, dict):
        return "corrupt", False, "policy metadata block is missing or malformed"
    schema_sha = policy_block.get("schema_sha256")
    policy_sha = policy_block.get("source_policy_sha256")
    if (schema_sha != "missing" and not _is_sha256_hex(schema_sha)) or not _is_sha256_hex(policy_sha):
        return "corrupt", False, "policy metadata requires valid schema_sha256 and source_policy_sha256"

    recon_block = payload.get("reconciliation")
    if not isinstance(recon_block, dict):
        return "corrupt", False, "reconciliation metadata block is missing or malformed"

    identities_block = payload.get("identities")
    if not isinstance(identities_block, dict):
        return "corrupt", False, "identities mapping is missing or malformed"
    for ident_key, record in identities_block.items():
        if not isinstance(record, dict) or record.get("identity") != ident_key:
            return "corrupt", False, f"malformed identity entry for {ident_key!r}"
        if record.get("mode") not in {"file", "immediate-directory"}:
            return "corrupt", False, f"invalid mode in baseline identity {ident_key!r}"
        if not _is_sha256_hex(record.get("content_sha256")):
            return "corrupt", False, f"invalid content_sha256 in baseline identity {ident_key!r}"
        if not isinstance(record.get("size"), int) or record.get("size", -1) < 0:
            return "corrupt", False, f"invalid size in baseline identity {ident_key!r}"
        members = record.get("bundle_members")
        if not isinstance(members, list):
            return "corrupt", False, f"bundle_members must be a list in baseline identity {ident_key!r}"
        for member in members:
            if (
                not isinstance(member, dict)
                or not isinstance(member.get("path"), str)
                or not _is_sha256_hex(member.get("sha256"))
                or not isinstance(member.get("size"), int)
            ):
                return "corrupt", False, f"malformed bundle_members entry in {ident_key!r}"

    # Scope & verification eligibility checks
    scope = recon_block.get("scope")
    if scope != "workspace-full":
        return (
            "partial-scope",
            False,
            f"baseline scope is {scope!r}; only workspace-full baselines are valid for workspace reuse",
        )
    if (
        recon_block.get("phase") != "after"
        or recon_block.get("claim") != "workspace-synced"
        or recon_block.get("claim_allowed") is not True
        or recon_block.get("coverage_complete") is not True
        or recon_block.get("source_immutability_verified") is not True
    ):
        return (
            "incompatible",
            False,
            "baseline was not produced by a verified after-phase workspace-synced run with source immutability",
        )
    status_counts = recon_block.get("status_counts")
    if not isinstance(status_counts, dict) or status_counts.get("uncertain", 0) != 0 or status_counts.get("skipped", 0) != 0:
        return (
            "incompatible",
            False,
            "baseline has non-zero uncertain or skipped counts and cannot be trusted as full coverage",
        )

    # Workspace identity check
    case_sensitive = bool(contract.get("case_sensitive_paths", True))
    current_ws = _workspace_identity(workspace, case_sensitive)
    expected_path_key = _path_key(current_ws["resolved_path"], case_sensitive)
    actual_path_key = _path_key(ws_path, case_sensitive)
    if ws_id != current_ws["workspace_id"] or actual_path_key != expected_path_key:
        return (
            "wrong-workspace",
            False,
            f"baseline belongs to workspace {ws_path!r}, not current workspace {current_ws['resolved_path']!r}",
        )

    # Schema and coverage policy check
    current_policy = _policy_metadata(
        workspace,
        contract,
        contract_path=contract_path,
        schema_path=schema_path,
    )
    if schema_sha != current_policy["schema_sha256"]:
        return (
            "stale-policy",
            False,
            "wiki/wiki-schema.md changed since the baseline was recorded",
        )
    if policy_sha != current_policy["source_policy_sha256"]:
        return (
            "stale-policy",
            False,
            "coverage-contract.json source policy changed since the baseline was recorded",
        )

    return (
        "valid",
        True,
        "verified workspace-full baseline matches current workspace, schema, and coverage policy",
    )


def load_and_validate_baseline(
    workspace: Path,
    contract: dict[str, Any],
    *,
    baseline_override: Path | str | None = None,
    contract_path: Path | None = None,
    schema_path: Path | None = None,
) -> dict[str, Any]:
    """Load the workspace baseline from disk and validate its structure, provenance, workspace, and policy."""
    resolved_ws = workspace.resolve()
    canonical_path, legacy_path = _resolve_baseline_authority_paths(resolved_ws, baseline_override)
    rel_canonical = canonical_path.relative_to(resolved_ws).as_posix()

    if canonical_path.exists() and legacy_path is not None and legacy_path.exists():
        rel_legacy = legacy_path.relative_to(resolved_ws).as_posix()
        return {
            "version": 1,
            "baseline_path": rel_canonical,
            "loaded_from_path": None,
            "legacy_filename_detected": True,
            "status": "conflict",
            "usable": False,
            "reason": (
                f"conflicting baseline authorities exist at both {rel_canonical} "
                f"and legacy {rel_legacy}; refusing to choose silently"
            ),
            "file_sha256": None,
            "sequence": 0,
            "baseline": None,
        }

    if canonical_path.exists():
        baseline_path = canonical_path
        legacy_detected = False
    elif legacy_path is not None and legacy_path.exists():
        baseline_path = legacy_path
        legacy_detected = True
    else:
        return {
            "version": 1,
            "baseline_path": rel_canonical,
            "loaded_from_path": None,
            "legacy_filename_detected": False,
            "status": "missing",
            "usable": False,
            "reason": f"no baseline file found at {rel_canonical}",
            "file_sha256": None,
            "sequence": 0,
            "baseline": None,
        }

    rel_loaded = baseline_path.relative_to(resolved_ws).as_posix()
    if baseline_path.is_dir() or baseline_path.is_symlink():
        return {
            "version": 1,
            "baseline_path": rel_canonical,
            "loaded_from_path": rel_loaded,
            "legacy_filename_detected": legacy_detected,
            "status": "corrupt",
            "usable": False,
            "reason": f"baseline path {rel_loaded} is not a regular file",
            "file_sha256": None,
            "sequence": 0,
            "baseline": None,
        }
    try:
        raw_bytes = baseline_path.read_bytes()
    except OSError as exc:
        return {
            "version": 1,
            "baseline_path": rel_canonical,
            "loaded_from_path": rel_loaded,
            "legacy_filename_detected": legacy_detected,
            "status": "corrupt",
            "usable": False,
            "reason": f"cannot read baseline file {rel_loaded}: {exc}",
            "file_sha256": None,
            "sequence": 0,
            "baseline": None,
        }
    file_sha256 = _sha256_bytes(raw_bytes)
    try:
        payload = json.loads(raw_bytes.decode("utf-8"))
    except (UnicodeError, json.JSONDecodeError) as exc:
        return {
            "version": 1,
            "baseline_path": rel_canonical,
            "loaded_from_path": rel_loaded,
            "legacy_filename_detected": legacy_detected,
            "status": "corrupt",
            "usable": False,
            "reason": f"baseline file {rel_loaded} is not valid UTF-8 JSON: {exc}",
            "file_sha256": file_sha256,
            "sequence": 0,
            "baseline": None,
        }

    status, usable, reason = validate_baseline_payload(
        payload,
        resolved_ws,
        contract,
        contract_path=contract_path,
        schema_path=schema_path,
    )
    seq = (
        payload.get("baseline_sequence")
        if isinstance(payload, dict)
        and isinstance(payload.get("baseline_sequence"), int)
        and not isinstance(payload.get("baseline_sequence"), bool)
        else 0
    )
    return {
        "version": 1,
        "baseline_path": rel_canonical,
        "loaded_from_path": rel_loaded,
        "legacy_filename_detected": legacy_detected,
        "status": status,
        "usable": usable,
        "reason": reason,
        "file_sha256": file_sha256,
        "sequence": seq,
        "baseline": payload if usable else None,
    }


def compare_with_baseline(
    workspace: Path,
    contract: dict[str, Any],
    *,
    scope: str = "workspace-full",
    root_id: str | None = None,
    source_ids: list[str] | None = None,
    baseline_override: Path | str | None = None,
    contract_path: Path | None = None,
    schema_path: Path | None = None,
) -> dict[str, Any]:
    """Compare current declared sources against the durable workspace baseline and build a classification manifest."""
    if scope not in VALID_SCOPES:
        raise ContractError(f"invalid scope: {scope}")
    resolved_ws = workspace.resolve()
    inventory = build_inventory(resolved_ws, contract)
    required = _scope_identities(inventory, scope, root_id, source_ids or [])
    represented = inventory["represented"]
    stale_set = set(inventory["stale_provenance"])
    current_identities = _snapshot_identities(resolved_ws, contract, inventory)

    validation = load_and_validate_baseline(
        resolved_ws,
        contract,
        baseline_override=baseline_override,
        contract_path=contract_path,
        schema_path=schema_path,
    )
    usable = validation["usable"]
    baseline_status = validation["status"]
    baseline_reason = validation["reason"]
    baseline_identities: dict[str, dict[str, Any]] = (
        validation["baseline"]["identities"] if usable and validation["baseline"] else {}
    )

    # Identify removed baseline identities whose paths are now in stale_provenance for move/rename pairing
    removed_by_hash: dict[tuple[str, str], list[dict[str, Any]]] = {}
    deleted_identities: list[str] = []
    if usable:
        for old_id, old_rec in sorted(baseline_identities.items(), key=lambda item: item[0].casefold()):
            if scope == "root-full" and old_rec.get("root_id") != root_id:
                continue
            if old_id not in current_identities:
                deleted_identities.append(old_id)
                key = (old_rec.get("root_id", ""), old_rec.get("content_sha256", ""))
                removed_by_hash.setdefault(key, []).append(old_rec)

    claimed_previous_paths: set[str] = set()
    classifications: list[dict[str, Any]] = []
    manifest_entries: list[dict[str, Any]] = []

    for identity in required:
        curr = current_identities[identity]
        is_represented = identity in represented
        old_rec = baseline_identities.get(identity) if usable else None

        if not usable:
            if is_represented:
                status = "uncertain"
                reused = False
                semantic_read = True
                change_kind = "fallback_uncertain"
                reason = f"baseline_{baseline_status}: {baseline_reason}"
            else:
                status = "new"
                reused = False
                semantic_read = True
                change_kind = "added"
                reason = "unrepresented_in_wiki"
            entry: dict[str, Any] = {"identity": identity, "status": status}
        elif old_rec is not None:
            old_sha = old_rec["content_sha256"]
            curr_sha = curr["content_sha256"]
            old_members = old_rec.get("bundle_members", [])
            curr_members = curr.get("bundle_members", [])
            old_member_paths = [m["path"] for m in old_members]
            curr_member_paths = [m["path"] for m in curr_members]
            old_rep = set(old_rec.get("represented_by", []))
            curr_rep = set(represented.get(identity, []))
            stale_overlap = sorted(old_rep & stale_set, key=str.casefold)

            if not is_represented:
                status = "new"
                reused = False
                semantic_read = True
                change_kind = "added"
                reason = "unrepresented_in_wiki"
                entry = {"identity": identity, "status": status}
            elif stale_overlap:
                status = "changed"
                reused = False
                semantic_read = True
                change_kind = "provenance_drift"
                reason = "previously recorded provenance path became stale"
                entry = {
                    "identity": identity,
                    "status": status,
                    "previous_paths": stale_overlap,
                }
                claimed_previous_paths.update(stale_overlap)
            elif curr_sha == old_sha and curr_member_paths == old_member_paths and bool(curr_rep):
                status = "represented-unchanged"
                reused = True
                semantic_read = False
                change_kind = "unchanged"
                reason = "baseline_hash_match"
                entry = {"identity": identity, "status": status}
            else:
                status = "changed"
                reused = False
                semantic_read = True
                if curr["mode"] == "immediate-directory" and curr_member_paths != old_member_paths:
                    change_kind = "bundle_membership_changed"
                    reason = "bundle member file list changed since baseline"
                else:
                    change_kind = "content_edited"
                    reason = "source content SHA-256 changed since baseline"
                entry = {"identity": identity, "status": status}
        else:
            if is_represented:
                status = "uncertain"
                reused = False
                semantic_read = True
                change_kind = "missing_from_baseline"
                reason = "identity has wiki provenance but was absent from baseline"
                entry = {"identity": identity, "status": status}
            else:
                # Check if this unrepresented identity is a moved/renamed source from a deleted baseline identity
                candidates = removed_by_hash.get((curr["root_id"], curr["content_sha256"]), [])
                stale_candidates: list[str] = []
                for cand in candidates:
                    for old_path in [cand["path"], *cand.get("represented_by", [])]:
                        if old_path in stale_set and old_path not in claimed_previous_paths:
                            stale_candidates.append(old_path)
                unique_stale = sorted(set(stale_candidates), key=str.casefold)
                if len(unique_stale) == 1:
                    status = "changed"
                    reused = False
                    semantic_read = True
                    change_kind = "moved_or_renamed"
                    reason = f"moved or renamed from {unique_stale[0]}"
                    entry = {
                        "identity": identity,
                        "status": status,
                        "previous_paths": unique_stale,
                    }
                    claimed_previous_paths.update(unique_stale)
                else:
                    status = "new"
                    reused = False
                    semantic_read = True
                    change_kind = "added"
                    reason = "added_since_baseline"
                    entry = {"identity": identity, "status": status}

        manifest_entries.append(entry)
        classifications.append(
            {
                "identity": identity,
                "path": curr["path"],
                "mode": curr["mode"],
                "status": status,
                "baseline_reused": reused,
                "semantic_read_required": semantic_read,
                "change_kind": change_kind,
                "reason": reason,
                "content_sha256": curr["content_sha256"],
                "previous_paths": entry.get("previous_paths", []),
            }
        )

    status_counts = {
        status: sum(1 for item in classifications if item["status"] == status)
        for status in sorted(VALID_STATUSES)
    }
    reused_count = sum(1 for item in classifications if item["baseline_reused"])
    semantic_read_count = sum(1 for item in classifications if item["semantic_read_required"])
    avoided_count = sum(
        1
        for item in classifications
        if item["baseline_reused"] and not item["semantic_read_required"]
    )
    parent_sha_token = validation["file_sha256"] if validation["file_sha256"] is not None else "none"
    return {
        "version": 1,
        "scope": scope,
        "baseline_path": validation["baseline_path"],
        "loaded_from_path": validation.get("loaded_from_path"),
        "legacy_filename_detected": validation.get("legacy_filename_detected", False),
        "baseline_status": baseline_status,
        "baseline_usable": usable,
        "baseline_reason": baseline_reason,
        "parent_baseline_sha256": validation["file_sha256"],
        "parent_baseline_sequence": validation["sequence"],
        "eligible_count": len(required),
        "status_counts": status_counts,
        "baseline_reused_count": reused_count,
        "semantic_read_required_count": semantic_read_count,
        "semantic_reads_avoided_count": avoided_count,
        "deleted_identities": deleted_identities,
        "stale_provenance": inventory["stale_provenance"],
        "classifications": classifications,
        "manifest": {
            "version": 1,
            "parent_baseline_sha256": parent_sha_token,
            "parent_baseline_sequence": validation["sequence"],
            "entries": manifest_entries,
        },
    }


def cleanup_abandoned_candidates(
    workspace: Path,
    *,
    baseline_override: Path | str | None = None,
    remove_lock: bool = False,
    _post_replace_own_candidate: str | None = None,
) -> dict[str, Any]:
    """Remove abandoned baseline candidate files after verifying no active publisher owns them."""
    resolved_ws = workspace.resolve()
    canonical_path, legacy_path = _resolve_baseline_authority_paths(resolved_ws, baseline_override)
    baseline_dir = canonical_path.parent
    lock_path = baseline_dir / BASELINE_LOCK_FILENAME
    removed_candidates: list[str] = []
    preserved_candidates: list[str] = []
    removed_locks: list[str] = []
    preserved_locks: list[str] = []
    authority_conflict = (
        canonical_path.exists() and legacy_path is not None and legacy_path.exists()
    )

    if _post_replace_own_candidate is not None:
        active_publication = False
        lock_status = "self_post_replace_cleanup"
        if baseline_dir.is_dir():
            for entry in sorted(baseline_dir.iterdir(), key=lambda item: item.name.casefold()):
                if (
                    entry.is_file()
                    and entry.name.startswith(BASELINE_CANDIDATE_PREFIX)
                    and entry.name.endswith(".tmp")
                ):
                    rel_entry = entry.relative_to(resolved_ws).as_posix()
                    cand_pid = _candidate_pid(entry.name)
                    if entry.name == _post_replace_own_candidate or (
                        cand_pid is not None and cand_pid != os.getpid() and _is_pid_alive(cand_pid)
                    ):
                        preserved_candidates.append(rel_entry)
                    else:
                        entry.unlink()
                        removed_candidates.append(rel_entry)
        return {
            "version": 1,
            "baseline_dir": baseline_dir.relative_to(resolved_ws).as_posix(),
            "active_publication": active_publication,
            "lock_status": lock_status,
            "authority_conflict": authority_conflict,
            "removed_candidates": removed_candidates,
            "preserved_candidates": preserved_candidates,
            "removed_locks": removed_locks,
            "preserved_locks": preserved_locks,
            "current_baseline_exists": canonical_path.is_file(),
            "legacy_baseline_exists": bool(legacy_path and legacy_path.is_file()),
        }

    lock_info = _inspect_publisher_lock(lock_path)
    active_publication = bool(lock_info["active"])
    lock_status = lock_info["reason"]

    if baseline_dir.is_dir():
        for entry in sorted(baseline_dir.iterdir(), key=lambda item: item.name.casefold()):
            if (
                entry.is_file()
                and entry.name.startswith(BASELINE_CANDIDATE_PREFIX)
                and entry.name.endswith(".tmp")
            ):
                rel_entry = entry.relative_to(resolved_ws).as_posix()
                cand_pid = _candidate_pid(entry.name)
                if active_publication:
                    lock_cand = lock_info.get("candidate_name")
                    lock_pid = lock_info.get("pid")
                    is_live_candidate = (
                        (lock_cand is not None and entry.name == lock_cand)
                        or (lock_cand is None and (cand_pid is None or cand_pid == lock_pid))
                        or (cand_pid is not None and _is_pid_alive(cand_pid))
                    )
                    if is_live_candidate:
                        preserved_candidates.append(rel_entry)
                    else:
                        entry.unlink()
                        removed_candidates.append(rel_entry)
                else:
                    entry.unlink()
                    removed_candidates.append(rel_entry)
            elif entry.is_file() and entry.name == BASELINE_LOCK_FILENAME:
                rel_lock = entry.relative_to(resolved_ws).as_posix()
                if active_publication:
                    preserved_locks.append(rel_lock)
                elif remove_lock:
                    entry.unlink()
                    removed_locks.append(rel_lock)
                else:
                    preserved_locks.append(rel_lock)

    return {
        "version": 1,
        "baseline_dir": baseline_dir.relative_to(resolved_ws).as_posix(),
        "active_publication": active_publication,
        "lock_status": lock_status,
        "authority_conflict": authority_conflict,
        "removed_candidates": removed_candidates,
        "preserved_candidates": preserved_candidates,
        "removed_locks": removed_locks,
        "preserved_locks": preserved_locks,
        "current_baseline_exists": canonical_path.is_file(),
        "legacy_baseline_exists": bool(legacy_path and legacy_path.is_file()),
    }


def migrate_baseline_filename(
    workspace: Path,
    contract: dict[str, Any],
    *,
    baseline_override: Path | str | None = None,
    contract_path: Path | None = None,
    schema_path: Path | None = None,
    _before_rename_hook: Callable[[Path, Path], None] | None = None,
    _replace_func: Callable[[Path, Path], None] | None = None,
) -> dict[str, Any]:
    """Safely migrate legacy unnumbered current-baseline.json to 1.) current-baseline.json under lock."""
    resolved_ws = workspace.resolve()
    canonical_path, legacy_path = _resolve_baseline_authority_paths(resolved_ws, baseline_override)
    if legacy_path is None:
        raise ContractError(
            "baseline filename migration requires the canonical workspace baseline path"
        )
    rel_canonical = canonical_path.relative_to(resolved_ws).as_posix()
    rel_legacy = legacy_path.relative_to(resolved_ws).as_posix()
    baseline_dir = canonical_path.parent
    baseline_dir.mkdir(parents=True, exist_ok=True)
    lock_path = baseline_dir / BASELINE_LOCK_FILENAME

    try:
        lock_fd = os.open(str(lock_path), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError as exc:
        raise ContractError(
            f"concurrent baseline operation refused: lock file exists at {lock_path.relative_to(resolved_ws).as_posix()}"
        ) from exc

    try:
        lock_metadata = {
            "version": 1,
            "pid": os.getpid(),
            "operation": "migrate-baseline-name",
            "recorded_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }
        os.write(lock_fd, (json.dumps(lock_metadata, sort_keys=True) + "\n").encode("utf-8"))
        os.fsync(lock_fd)
        os.close(lock_fd)
        lock_fd = -1

        if canonical_path.exists() and legacy_path.exists():
            raise ContractError(
                f"conflicting baseline authorities exist at both {rel_canonical} and legacy {rel_legacy}; "
                "refusing to choose silently"
            )
        if not canonical_path.exists() and not legacy_path.exists():
            raise ContractError(
                f"no baseline file found at {rel_canonical} or legacy {rel_legacy}"
            )
        if canonical_path.exists():
            validation = load_and_validate_baseline(
                resolved_ws,
                contract,
                baseline_override=canonical_path,
                contract_path=contract_path,
                schema_path=schema_path,
            )
            if validation["status"] in {"corrupt", "incompatible", "partial-scope", "wrong-workspace"}:
                raise ContractError(
                    f"existing canonical baseline is invalid ({validation['status']}): {validation['reason']}"
                )
            return {
                "version": 1,
                "migrated": False,
                "already_canonical": True,
                "previous_path": rel_canonical,
                "baseline_path": rel_canonical,
                "baseline_sha256": validation["file_sha256"],
                "baseline_sequence": validation["sequence"],
                "validation_status": validation["status"],
                "usable": validation["usable"],
                "reason": validation["reason"],
            }

        # Only legacy_path exists: validate its structure, lineage, and workspace ownership before renaming
        pre_validation = load_and_validate_baseline(
            resolved_ws,
            contract,
            baseline_override=canonical_path,
            contract_path=contract_path,
            schema_path=schema_path,
        )
        if pre_validation["status"] not in {"valid", "stale-policy"}:
            raise ContractError(
                f"refusing to migrate invalid legacy baseline ({pre_validation['status']}): {pre_validation['reason']}"
            )
        pre_sha = pre_validation["file_sha256"]
        pre_seq = pre_validation["sequence"]

        if _before_rename_hook is not None:
            _before_rename_hook(legacy_path, canonical_path)

        replacer = _replace_func or _replace_with_retry
        replacer(legacy_path, canonical_path)

        cleanup_abandoned_candidates(
            resolved_ws,
            baseline_override=canonical_path,
            remove_lock=False,
            _post_replace_own_candidate="",
        )

        post_validation = load_and_validate_baseline(
            resolved_ws,
            contract,
            baseline_override=canonical_path,
            contract_path=contract_path,
            schema_path=schema_path,
        )
        if (
            post_validation["file_sha256"] != pre_sha
            or post_validation["sequence"] != pre_seq
            or legacy_path.exists()
        ):
            raise ContractError(
                "baseline filename migration failed post-rename lineage or single-authority verification"
            )
        return {
            "version": 1,
            "migrated": True,
            "already_canonical": False,
            "previous_path": rel_legacy,
            "baseline_path": rel_canonical,
            "baseline_sha256": post_validation["file_sha256"],
            "baseline_sequence": post_validation["sequence"],
            "validation_status": post_validation["status"],
            "usable": post_validation["usable"],
            "reason": post_validation["reason"],
        }
    finally:
        if lock_fd != -1:
            try:
                os.close(lock_fd)
            except OSError:
                pass
        if lock_path.exists():
            try:
                lock_path.unlink()
            except OSError:
                pass


def publish_baseline(
    workspace: Path,
    contract: dict[str, Any],
    manifest: dict[str, Any],
    *,
    scope: str = "workspace-full",
    claim: str = "workspace-synced",
    before_source_state: dict[str, Any] | None = None,
    source_immutability_verified: bool = True,
    expected_parent_sha256: str | None = None,
    expected_sequence: int | None = None,
    baseline_override: Path | str | None = None,
    contract_path: Path | None = None,
    schema_path: Path | None = None,
    recorded_at: str | None = None,
    _before_replace_hook: Callable[[Path, Path], None] | None = None,
    _replace_func: Callable[[Path, Path], None] | None = None,
    _legacy_seed_verified_files: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Stage and atomically publish the single authoritative workspace baseline after verified completion."""
    resolved_ws = workspace.resolve()
    if scope != "workspace-full":
        raise ContractError(
            f"baseline publication refused: scope is {scope!r}, but only workspace-full runs may publish a workspace baseline"
        )
    if claim != "workspace-synced":
        raise ContractError(
            f"baseline publication refused: claim is {claim!r}, but workspace-synced is required"
        )
    if not source_immutability_verified:
        raise ContractError(
            "baseline publication refused: source_immutability_verified is False"
        )
    if not isinstance(before_source_state, dict):
        raise ContractError(
            "baseline publication refused: verified before_source_state snapshot is required"
        )
    if before_source_state.get("version") != 1 or not isinstance(before_source_state.get("identities"), dict):
        raise ContractError(
            "baseline publication refused: before_source_state must be a valid version 1 capture-state snapshot"
        )

    # Validate bound parent baseline expectations before acquiring lock
    manifest_parent_sha_raw = manifest.get("parent_baseline_sha256") if isinstance(manifest, dict) else None
    manifest_parent_seq_raw = manifest.get("parent_baseline_sequence") if isinstance(manifest, dict) else None
    before_parent_sha_raw = before_source_state.get("parent_baseline_sha256")
    before_parent_seq_raw = before_source_state.get("parent_baseline_sequence")

    if (
        expected_parent_sha256 is None
        and expected_sequence is None
        and manifest_parent_sha_raw is None
        and manifest_parent_seq_raw is None
    ):
        raise ContractError(
            "baseline publication refused: bound parent baseline expectation is required "
            "(via comparison manifest parent_baseline_sha256/parent_baseline_sequence or "
            "explicit expected_parent_sha256/expected_sequence)"
        )
    if before_parent_sha_raw is None or before_parent_seq_raw is None:
        raise ContractError(
            "baseline publication refused: before_source_state is missing bound parent_baseline_sha256/parent_baseline_sequence"
        )

    expected_sha_candidates: list[tuple[str, str]] = []
    if expected_parent_sha256 is not None:
        expected_sha_candidates.append(
            ("expected_parent_sha256", _normalize_expected_parent_sha256(expected_parent_sha256, "expected_parent_sha256"))
        )
    if manifest_parent_sha_raw is not None:
        expected_sha_candidates.append(
            ("manifest.parent_baseline_sha256", _normalize_expected_parent_sha256(manifest_parent_sha_raw, "manifest.parent_baseline_sha256"))
        )
    expected_sha_candidates.append(
        ("before_source_state.parent_baseline_sha256", _normalize_expected_parent_sha256(before_parent_sha_raw, "before_source_state.parent_baseline_sha256"))
    )

    expected_seq_candidates: list[tuple[str, int]] = []
    if expected_sequence is not None:
        expected_seq_candidates.append(
            ("expected_sequence", _normalize_expected_sequence(expected_sequence, "expected_sequence"))
        )
    if manifest_parent_seq_raw is not None:
        expected_seq_candidates.append(
            ("manifest.parent_baseline_sequence", _normalize_expected_sequence(manifest_parent_seq_raw, "manifest.parent_baseline_sequence"))
        )
    expected_seq_candidates.append(
        ("before_source_state.parent_baseline_sequence", _normalize_expected_sequence(before_parent_seq_raw, "before_source_state.parent_baseline_sequence"))
    )

    recon_result, recon_failed = reconcile(
        resolved_ws,
        contract,
        manifest,
        scope="workspace-full",
        root_id=None,
        source_ids=[],
        claim="workspace-synced",
        phase="after",
    )
    if recon_failed or not recon_result["claim_allowed"] or not recon_result["coverage_complete"]:
        raise ContractError(
            "baseline publication refused: after-phase workspace-synced reconciliation did not pass"
        )

    after_source_state = capture_source_state(
        resolved_ws,
        contract,
        baseline_override=baseline_override,
    )
    immutability = verify_source_immutability(before_source_state, after_source_state)
    if not immutability["immutable"]:
        raise ContractError(
            "baseline publication refused: source immutability verification failed"
        )
    immutability_ok = True

    target_path, legacy_path = _resolve_baseline_authority_paths(resolved_ws, baseline_override)
    baseline_dir = target_path.parent
    baseline_dir.mkdir(parents=True, exist_ok=True)
    lock_path = baseline_dir / BASELINE_LOCK_FILENAME
    candidate_name = f"{BASELINE_CANDIDATE_PREFIX}{os.getpid()}-{uuid.uuid4().hex}.tmp"
    try:
        lock_fd = os.open(str(lock_path), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError as exc:
        raise ContractError(
            f"concurrent baseline publication refused: lock file exists at {lock_path.relative_to(resolved_ws).as_posix()}"
        ) from exc

    candidate_path: Path | None = None
    try:
        lock_metadata = {
            "version": 1,
            "pid": os.getpid(),
            "candidate_name": candidate_name,
            "recorded_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }
        os.write(lock_fd, (json.dumps(lock_metadata, sort_keys=True) + "\n").encode("utf-8"))
        os.fsync(lock_fd)
        os.close(lock_fd)
        lock_fd = -1

        disk_token = _current_disk_baseline_token(resolved_ws, target_path)
        existing_sha256: str | None = disk_token["sha256"] if disk_token["exists"] else None
        actual_sha_token: str = disk_token["sha256"]
        existing_sequence: int = disk_token["sequence"]
        legacy_active: bool = bool(disk_token.get("legacy_active"))

        for label, expected_sha in expected_sha_candidates:
            if expected_sha != actual_sha_token:
                if expected_sha == "none" and existing_sha256 is not None:
                    raise ContractError(
                        f"concurrent baseline publication detected ({label}): a baseline was created by another run while this run was in progress"
                    )
                raise ContractError(
                    f"concurrent baseline publication detected ({label}): expected parent baseline SHA-256 {expected_sha}, found {actual_sha_token}"
                )

        for label, expected_seq in expected_seq_candidates:
            if expected_seq != existing_sequence:
                raise ContractError(
                    f"concurrent baseline publication detected ({label}): expected baseline sequence {expected_seq}, found {existing_sequence}"
                )

        # Verify that any represented-unchanged entries in manifest genuinely match the valid on-disk parent baseline
        # (or, during first-baseline legacy seeding when no durable baseline exists yet, match the verified legacy snapshot)
        unchanged_entries = [
            entry["identity"]
            for entry in manifest.get("entries", [])
            if isinstance(entry, dict) and entry.get("status") == "represented-unchanged"
        ]
        if unchanged_entries:
            if _legacy_seed_verified_files is not None and not disk_token["exists"]:
                current_identities = after_source_state["identities"]
                for ident in unchanged_entries:
                    curr_rec = current_identities.get(ident)
                    if not isinstance(curr_rec, dict):
                        raise ContractError(
                            f"baseline seed refused: identity {ident!r} is marked represented-unchanged "
                            "but was not found in current eligible identities"
                        )
                    if curr_rec.get("mode") == "file":
                        rel_p = curr_rec["path"]
                        leg_meta = _legacy_seed_verified_files.get(rel_p)
                        if (
                            not isinstance(leg_meta, dict)
                            or leg_meta.get("sha256") != curr_rec.get("content_sha256")
                        ):
                            raise ContractError(
                                f"baseline seed refused: represented-unchanged file {rel_p!r} "
                                "does not match verified legacy snapshot hash"
                            )
                    else:
                        members = curr_rec.get("bundle_members", [])
                        if not members:
                            raise ContractError(
                                f"baseline seed refused: represented-unchanged bundle {ident!r} has no member files"
                            )
                        for member in members:
                            rel_p = member["path"]
                            leg_meta = _legacy_seed_verified_files.get(rel_p)
                            if (
                                not isinstance(leg_meta, dict)
                                or leg_meta.get("sha256") != member.get("sha256")
                            ):
                                raise ContractError(
                                    f"baseline seed refused: represented-unchanged bundle member {rel_p!r} "
                                    "does not match verified legacy snapshot hash"
                                )
            else:
                parent_validation = load_and_validate_baseline(
                    resolved_ws,
                    contract,
                    baseline_override=target_path,
                    contract_path=contract_path,
                    schema_path=schema_path,
                )
                if not parent_validation["usable"] or not isinstance(parent_validation.get("baseline"), dict):
                    raise ContractError(
                        "baseline publication refused: manifest contains represented-unchanged identities, "
                        f"but no valid parent baseline exists ({parent_validation['status']}: {parent_validation['reason']})"
                    )
                parent_identities = parent_validation["baseline"].get("identities", {})
                current_identities = after_source_state["identities"]
                for ident in unchanged_entries:
                    old_rec = parent_identities.get(ident)
                    curr_rec = current_identities.get(ident)
                    if not isinstance(old_rec, dict) or not isinstance(curr_rec, dict):
                        raise ContractError(
                            f"baseline publication refused: identity {ident!r} is marked represented-unchanged "
                            "but was absent from the parent baseline"
                        )
                    if (
                        curr_rec.get("content_sha256") != old_rec.get("content_sha256")
                        or curr_rec.get("bundle_members", []) != old_rec.get("bundle_members", [])
                    ):
                        raise ContractError(
                            f"baseline publication refused: identity {ident!r} is marked represented-unchanged "
                            "but its source content or bundle membership changed since the parent baseline"
                        )

        next_sequence = existing_sequence + 1 if existing_sequence > 0 else 1
        timestamp = recorded_at or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        case_sensitive = bool(contract.get("case_sensitive_paths", True))
        payload: dict[str, Any] = {
            "format": BASELINE_FORMAT,
            "version": BASELINE_VERSION,
            "baseline_sequence": next_sequence,
            "recorded_at": timestamp,
            "parent_baseline_sha256": existing_sha256,
            "workspace": _workspace_identity(resolved_ws, case_sensitive),
            "policy": _policy_metadata(
                resolved_ws,
                contract,
                contract_path=contract_path,
                schema_path=schema_path,
            ),
            "reconciliation": {
                "scope": "workspace-full",
                "phase": "after",
                "claim": "workspace-synced",
                "claim_allowed": True,
                "coverage_complete": True,
                "source_immutability_verified": immutability_ok,
                "eligible_count": recon_result["eligible_count"],
                "classified_count": recon_result["classified_count"],
                "status_counts": recon_result["status_counts"],
            },
            "identities": after_source_state["identities"],
        }

        status, usable, reason = validate_baseline_payload(
            payload,
            resolved_ws,
            contract,
            contract_path=contract_path,
            schema_path=schema_path,
        )
        if not usable or status != "valid":
            raise ContractError(f"refusing to stage invalid baseline candidate ({status}): {reason}")

        candidate_path = baseline_dir / candidate_name
        serialized = json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
        with open(candidate_path, "wb") as handle:
            handle.write(serialized.encode("utf-8"))
            handle.flush()
            os.fsync(handle.fileno())

        staged_check = load_and_validate_baseline(
            resolved_ws,
            contract,
            baseline_override=candidate_path,
            contract_path=contract_path,
            schema_path=schema_path,
        )
        if not staged_check["usable"] or staged_check["status"] != "valid":
            raise ContractError(
                f"staged baseline candidate failed readback validation: {staged_check['reason']}"
            )

        replacer = _replace_func or _replace_with_retry
        if legacy_active and legacy_path is not None and legacy_path.exists() and not target_path.exists():
            # Adopt the legacy unnumbered file into the canonical filename first so two authorities never coexist
            _replace_with_retry(legacy_path, target_path)

        if _before_replace_hook is not None:
            _before_replace_hook(candidate_path, target_path)

        replacer(candidate_path, target_path)
        candidate_path = None

        # Remove any older leftover .tmp candidates from prior interrupted runs so only 1.) current-baseline.json remains
        cleanup_abandoned_candidates(
            resolved_ws,
            baseline_override=target_path,
            remove_lock=False,
            _post_replace_own_candidate=candidate_name,
        )

        published_check = load_and_validate_baseline(
            resolved_ws,
            contract,
            baseline_override=target_path,
            contract_path=contract_path,
            schema_path=schema_path,
        )
        if not published_check["usable"]:
            raise ContractError(
                f"published baseline failed post-replace validation: {published_check['reason']}"
            )

        return {
            "version": 1,
            "published": True,
            "baseline_path": target_path.relative_to(resolved_ws).as_posix(),
            "baseline_sha256": published_check["file_sha256"],
            "baseline_sequence": next_sequence,
            "parent_baseline_sha256": existing_sha256,
            "eligible_count": recon_result["eligible_count"],
            "source_file_count": after_source_state["file_count"],
        }
    finally:
        if lock_fd != -1:
            try:
                os.close(lock_fd)
            except OSError:
                pass
        if candidate_path is not None and candidate_path.exists():
            try:
                candidate_path.unlink()
            except OSError:
                pass
        if lock_path.exists():
            try:
                lock_path.unlink()
            except OSError:
                pass


def _extract_policy_files_from_snapshot(
    workspace: Path,
    contract: dict[str, Any],
    snapshot_obj: dict[str, Any],
    label: str,
) -> tuple[dict[str, dict[str, Any]], str | None]:
    """Extract and validate policy-covered file entries from a legacy or capture-state snapshot."""
    if (
        snapshot_obj.get("version") == 1
        and isinstance(snapshot_obj.get("files"), dict)
    ):
        raw_map = snapshot_obj["files"]
    else:
        raw_map = snapshot_obj
    if not isinstance(raw_map, dict) or not raw_map:
        return {}, f"{label} contains no file hash entries"
    extracted: dict[str, dict[str, Any]] = {}
    for raw_path, meta in raw_map.items():
        if not isinstance(raw_path, str) or not isinstance(meta, dict):
            return {}, f"{label} contains malformed entry for {raw_path!r}"
        norm_path = _normalize_relative(raw_path, f"{label} path")
        if not _is_policy_covered_file(workspace, contract, norm_path):
            continue
        sha_val = meta.get("sha256")
        size_val = meta.get("size")
        if not _is_sha256_hex(sha_val):
            return {}, f"{label} is missing a valid 64-hex sha256 for policy-covered file {norm_path!r}"
        if size_val is not None and (not isinstance(size_val, int) or isinstance(size_val, bool) or size_val < 0):
            return {}, f"{label} has an invalid size for policy-covered file {norm_path!r}"
        extracted[norm_path] = {
            "sha256": sha_val,
            "size": size_val,
        }
    return extracted, None


def seed_baseline_from_evidence(
    workspace: Path,
    contract: dict[str, Any],
    evidence_dir: Path,
    *,
    baseline_override: Path | str | None = None,
    contract_path: Path | None = None,
    schema_path: Path | None = None,
) -> dict[str, Any]:
    """Verify retained tmp run evidence and seed the first durable baseline only if current sources and coverage still match."""
    resolved_ws = workspace.resolve()
    resolved_ev = (evidence_dir if evidence_dir.is_absolute() else (resolved_ws / evidence_dir)).resolve()
    if resolved_ws not in resolved_ev.parents:
        raise ContractError(f"evidence directory escapes workspace: {resolved_ev}")
    if not resolved_ev.is_dir():
        raise ContractError(f"evidence directory does not exist: {resolved_ev}")

    disk_token = _current_disk_baseline_token(resolved_ws, baseline_override)
    if disk_token["exists"]:
        rel_active = disk_token["active_path"].relative_to(resolved_ws).as_posix()
        return {
            "version": 1,
            "seeded": False,
            "reason": (
                f"a durable baseline already exists at {rel_active}; "
                "seed-baseline only seeds a missing first baseline from verified legacy evidence"
            ),
        }

    gate_after_path = resolved_ev / "gate-after.json"
    verification_path = resolved_ev / "verification.json"
    manifest_after_path = resolved_ev / "manifest-after.json"
    source_after_path: Path | None = None
    for cand_name in ("source-after.json", "baseline-after.json", "source-before.json", "baseline-before.json"):
        cand = resolved_ev / cand_name
        if cand.is_file():
            source_after_path = cand
            break

    for req_path, label in (
        (gate_after_path, "gate-after.json"),
        (verification_path, "verification.json"),
        (manifest_after_path, "manifest-after.json"),
        (source_after_path, "source snapshot JSON"),
    ):
        if req_path is None or not req_path.is_file():
            return {
                "version": 1,
                "seeded": False,
                "reason": f"evidence directory is missing required {label}",
            }

    assert source_after_path is not None
    gate_after = _load_json(gate_after_path, "gate-after")
    verification = _load_json(verification_path, "verification")
    manifest_after = _load_json(manifest_after_path, "manifest-after")
    source_snapshot = _load_json(source_after_path, "source snapshot")

    if (
        gate_after.get("scope") != "workspace-full"
        or gate_after.get("phase") != "after"
        or gate_after.get("claim") != "workspace-synced"
        or gate_after.get("claim_allowed") is not True
        or gate_after.get("coverage_complete") is not True
    ):
        return {
            "version": 1,
            "seeded": False,
            "reason": "retained evidence does not represent a completed after-phase workspace-synced run",
        }
    gate_status_counts = gate_after.get("status_counts")
    if isinstance(gate_status_counts, dict) and (
        gate_status_counts.get("uncertain", 0) != 0 or gate_status_counts.get("skipped", 0) != 0
    ):
        return {
            "version": 1,
            "seeded": False,
            "reason": "retained gate-after evidence contains uncertain or skipped identities",
        }
    if verification.get("source_immutability") is not True:
        return {
            "version": 1,
            "seeded": False,
            "reason": "retained evidence did not pass source_immutability verification",
        }

    retained_files, extract_err = _extract_policy_files_from_snapshot(
        resolved_ws, contract, source_snapshot, "retained source snapshot"
    )
    if extract_err is not None:
        return {
            "version": 1,
            "seeded": False,
            "reason": extract_err,
        }

    # If both before and after snapshots exist in evidence_dir, verify they match across all policy-covered files
    before_cand: Path | None = None
    for b_name in ("source-before.json", "baseline-before.json"):
        cand = resolved_ev / b_name
        if cand.is_file() and cand != source_after_path:
            before_cand = cand
            break
    if before_cand is not None:
        before_snap_raw = _load_json(before_cand, "retained before source snapshot")
        retained_before, before_err = _extract_policy_files_from_snapshot(
            resolved_ws, contract, before_snap_raw, "retained before source snapshot"
        )
        if before_err is not None:
            return {
                "version": 1,
                "seeded": False,
                "reason": before_err,
            }
        if retained_before != retained_files:
            return {
                "version": 1,
                "seeded": False,
                "reason": "retained before and after source snapshots do not match across policy-covered files",
            }

    # Compare retained policy-covered file hashes against current source state
    current_state = capture_source_state(
        resolved_ws,
        contract,
        baseline_override=baseline_override,
    )
    current_files = current_state["files"]
    added_files = sorted(set(current_files) - set(retained_files), key=str.casefold)
    removed_files = sorted(set(retained_files) - set(current_files), key=str.casefold)
    modified_files = sorted(
        [
            path
            for path in (set(current_files) & set(retained_files))
            if current_files[path]["sha256"] != retained_files[path].get("sha256")
            or (
                retained_files[path].get("size") is not None
                and current_files[path]["size"] != retained_files[path].get("size")
            )
        ],
        key=str.casefold,
    )
    if added_files or removed_files or modified_files:
        return {
            "version": 1,
            "seeded": False,
            "reason": "current workspace sources have changed since the retained temporary evidence was captured",
            "added_files": added_files,
            "removed_files": removed_files,
            "modified_files": modified_files,
        }

    recon_now, recon_failed = reconcile(
        resolved_ws,
        contract,
        manifest_after,
        scope="workspace-full",
        root_id=None,
        source_ids=[],
        claim="workspace-synced",
        phase="after",
    )
    if recon_failed or not recon_now["claim_allowed"]:
        return {
            "version": 1,
            "seeded": False,
            "reason": "retained manifest no longer reconciles cleanly with current workspace and wiki provenance",
            "reconcile_errors": recon_now["errors"] + recon_now["claim_errors"],
            "omissions": recon_now["omissions"],
        }
    if (
        isinstance(gate_after.get("eligible_count"), int)
        and gate_after["eligible_count"] != recon_now["eligible_count"]
    ) or (
        isinstance(gate_status_counts, dict)
        and gate_status_counts != recon_now["status_counts"]
    ):
        return {
            "version": 1,
            "seeded": False,
            "reason": "retained gate-after counts do not match current coverage policy and manifest reconciliation",
        }

    published = publish_baseline(
        resolved_ws,
        contract,
        manifest_after,
        scope="workspace-full",
        claim="workspace-synced",
        before_source_state=current_state,
        expected_parent_sha256=current_state["parent_baseline_sha256"],
        expected_sequence=current_state["parent_baseline_sequence"],
        baseline_override=baseline_override,
        contract_path=contract_path,
        schema_path=schema_path,
        _legacy_seed_verified_files=retained_files,
    )
    return {
        "version": 1,
        "seeded": True,
        "reason": "verified temporary evidence matched current sources and seeded the durable baseline",
        "baseline_path": published["baseline_path"],
        "baseline_sha256": published["baseline_sha256"],
        "baseline_sequence": published["baseline_sequence"],
        "eligible_count": published["eligible_count"],
        "source_file_count": published["source_file_count"],
    }


def _resolve_workspace_and_contract(args: argparse.Namespace) -> tuple[Path, Path, dict[str, Any]]:
    workspace = Path(args.workspace).resolve()
    if not workspace.is_dir():
        raise ContractError(f"workspace is missing or not a directory: {workspace}")
    contract_path = Path(args.contract)
    if not contract_path.is_absolute():
        contract_path = workspace / contract_path
    contract_path = contract_path.resolve()
    if workspace not in contract_path.parents:
        raise ContractError(f"coverage contract escapes workspace: {contract_path}")
    contract = _load_contract(workspace, contract_path)
    return workspace, contract_path, contract


def _resolve_optional_in_workspace(workspace: Path, raw: str | None, label: str) -> Path | None:
    if not raw:
        return None
    candidate = Path(raw)
    if not candidate.is_absolute():
        candidate = workspace / candidate
    resolved = candidate.resolve()
    if workspace not in resolved.parents and resolved != workspace:
        raise ContractError(f"{label} escapes workspace: {resolved}")
    return resolved


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    inventory = subparsers.add_parser("inventory", help="enumerate identities and provenance")
    inventory.add_argument("--workspace", required=True)
    inventory.add_argument("--contract", required=True)

    check = subparsers.add_parser("check", help="validate a classification manifest")
    check.add_argument("--workspace", required=True)
    check.add_argument("--contract", required=True)
    check.add_argument("--manifest", required=True)
    check.add_argument("--scope", choices=sorted(VALID_SCOPES), required=True)
    check.add_argument("--root-id")
    check.add_argument("--source-id", action="append", default=[])
    check.add_argument("--claim", choices=sorted(VALID_CLAIMS), default="none")
    check.add_argument("--phase", choices=sorted(VALID_PHASES), default="before")

    capture = subparsers.add_parser("capture-state", help="capture read-only source file and identity hashes")
    capture.add_argument("--workspace", required=True)
    capture.add_argument("--contract", required=True)
    capture.add_argument("--baseline")
    capture.add_argument("--output")

    immutability = subparsers.add_parser("verify-immutability", help="verify zero source mutations against a before-state snapshot")
    immutability.add_argument("--workspace", required=True)
    immutability.add_argument("--contract", required=True)
    immutability.add_argument("--before", required=True)
    immutability.add_argument("--after")

    validate_bl = subparsers.add_parser("validate-baseline", help="load and validate the workspace durable baseline")
    validate_bl.add_argument("--workspace", required=True)
    validate_bl.add_argument("--contract", required=True)
    validate_bl.add_argument("--schema")
    validate_bl.add_argument("--baseline")

    compare_bl = subparsers.add_parser("compare-baseline", help="compare current sources against the durable baseline")
    compare_bl.add_argument("--workspace", required=True)
    compare_bl.add_argument("--contract", required=True)
    compare_bl.add_argument("--schema")
    compare_bl.add_argument("--baseline")
    compare_bl.add_argument("--scope", choices=sorted(VALID_SCOPES), default="workspace-full")
    compare_bl.add_argument("--root-id")
    compare_bl.add_argument("--source-id", action="append", default=[])
    compare_bl.add_argument("--manifest-out")

    publish_bl = subparsers.add_parser("publish-baseline", help="stage and atomically replace the workspace durable baseline")
    publish_bl.add_argument("--workspace", required=True)
    publish_bl.add_argument("--contract", required=True)
    publish_bl.add_argument("--manifest", required=True)
    publish_bl.add_argument("--schema")
    publish_bl.add_argument("--baseline")
    publish_bl.add_argument("--scope", choices=sorted(VALID_SCOPES), default="workspace-full")
    publish_bl.add_argument("--claim", choices=sorted(VALID_CLAIMS), default="workspace-synced")
    publish_bl.add_argument("--before-state")
    publish_bl.add_argument("--expected-parent-sha256")
    publish_bl.add_argument("--expected-sequence", type=int)

    seed_bl = subparsers.add_parser("seed-baseline", help="verify retained tmp run evidence and seed the durable baseline if current")
    seed_bl.add_argument("--workspace", required=True)
    seed_bl.add_argument("--contract", required=True)
    seed_bl.add_argument("--evidence-dir", required=True)
    seed_bl.add_argument("--schema")
    seed_bl.add_argument("--baseline")

    migrate_bl = subparsers.add_parser(
        "migrate-baseline-name",
        help="safely migrate legacy current-baseline.json to 1.) current-baseline.json",
    )
    migrate_bl.add_argument("--workspace", required=True)
    migrate_bl.add_argument("--contract", required=True)
    migrate_bl.add_argument("--schema")
    migrate_bl.add_argument("--baseline")

    recover_bl = subparsers.add_parser("recover-baseline", help="clean up abandoned baseline staging candidates and validate the current baseline")
    recover_bl.add_argument("--workspace", required=True)
    recover_bl.add_argument("--contract", required=True)
    recover_bl.add_argument("--schema")
    recover_bl.add_argument("--baseline")
    recover_bl.add_argument("--remove-lock", action="store_true")

    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        workspace, contract_path, contract = _resolve_workspace_and_contract(args)
        if args.command == "inventory":
            result = build_inventory(workspace, contract)
            print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False))
            return 0
        if args.command == "check":
            manifest_path = _resolve_optional_in_workspace(workspace, args.manifest, "manifest")
            assert manifest_path is not None
            manifest = _load_json(manifest_path, "manifest")
            result, failed = reconcile(
                workspace,
                contract,
                manifest,
                args.scope,
                args.root_id,
                args.source_id,
                args.claim,
                args.phase,
            )
            print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False))
            return 1 if failed else 0
        if args.command == "capture-state":
            baseline_path = _resolve_optional_in_workspace(workspace, args.baseline, "baseline")
            state = capture_source_state(
                workspace,
                contract,
                baseline_override=baseline_path,
            )
            serialized = json.dumps(state, indent=2, sort_keys=True, ensure_ascii=False)
            if args.output:
                out_path = _resolve_optional_in_workspace(workspace, args.output, "output")
                assert out_path is not None
                out_path.parent.mkdir(parents=True, exist_ok=True)
                out_path.write_text(serialized + "\n", encoding="utf-8")
            print(serialized)
            return 0
        if args.command == "verify-immutability":
            before_path = _resolve_optional_in_workspace(workspace, args.before, "before snapshot")
            assert before_path is not None
            before_state = _load_json(before_path, "before snapshot")
            if args.after:
                after_path = _resolve_optional_in_workspace(workspace, args.after, "after snapshot")
                assert after_path is not None
                after_state = _load_json(after_path, "after snapshot")
            else:
                after_state = capture_source_state(workspace, contract)
            result = verify_source_immutability(before_state, after_state)
            print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False))
            return 0 if result["immutable"] else 1
        if args.command == "validate-baseline":
            schema_path = _resolve_optional_in_workspace(workspace, args.schema, "schema")
            baseline_path = _resolve_optional_in_workspace(workspace, args.baseline, "baseline")
            result = load_and_validate_baseline(
                workspace,
                contract,
                baseline_override=baseline_path,
                contract_path=contract_path,
                schema_path=schema_path,
            )
            output = dict(result)
            output.pop("baseline", None)
            print(json.dumps(output, indent=2, sort_keys=True, ensure_ascii=False))
            return 0 if result["usable"] else 1
        if args.command == "compare-baseline":
            schema_path = _resolve_optional_in_workspace(workspace, args.schema, "schema")
            baseline_path = _resolve_optional_in_workspace(workspace, args.baseline, "baseline")
            result = compare_with_baseline(
                workspace,
                contract,
                scope=args.scope,
                root_id=args.root_id,
                source_ids=args.source_id,
                baseline_override=baseline_path,
                contract_path=contract_path,
                schema_path=schema_path,
            )
            if args.manifest_out:
                manifest_out = _resolve_optional_in_workspace(workspace, args.manifest_out, "manifest-out")
                assert manifest_out is not None
                manifest_out.parent.mkdir(parents=True, exist_ok=True)
                manifest_out.write_text(
                    json.dumps(result["manifest"], indent=2, sort_keys=True, ensure_ascii=False) + "\n",
                    encoding="utf-8",
                )
            print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False))
            return 0
        if args.command == "publish-baseline":
            manifest_path = _resolve_optional_in_workspace(workspace, args.manifest, "manifest")
            assert manifest_path is not None
            manifest = _load_json(manifest_path, "manifest")
            schema_path = _resolve_optional_in_workspace(workspace, args.schema, "schema")
            baseline_path = _resolve_optional_in_workspace(workspace, args.baseline, "baseline")
            if not args.before_state:
                raise ContractError(
                    "baseline publication refused: --before-state is required to verify source immutability"
                )
            before_path = _resolve_optional_in_workspace(workspace, args.before_state, "before-state")
            assert before_path is not None
            before_state = _load_json(before_path, "before-state")
            result = publish_baseline(
                workspace,
                contract,
                manifest,
                scope=args.scope,
                claim=args.claim,
                before_source_state=before_state,
                expected_parent_sha256=args.expected_parent_sha256,
                expected_sequence=args.expected_sequence,
                baseline_override=baseline_path,
                contract_path=contract_path,
                schema_path=schema_path,
            )
            print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False))
            return 0
        if args.command == "seed-baseline":
            evidence_dir = _resolve_optional_in_workspace(workspace, args.evidence_dir, "evidence-dir")
            assert evidence_dir is not None
            schema_path = _resolve_optional_in_workspace(workspace, args.schema, "schema")
            baseline_path = _resolve_optional_in_workspace(workspace, args.baseline, "baseline")
            result = seed_baseline_from_evidence(
                workspace,
                contract,
                evidence_dir,
                baseline_override=baseline_path,
                contract_path=contract_path,
                schema_path=schema_path,
            )
            print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False))
            return 0 if result["seeded"] else 1
        if args.command == "migrate-baseline-name":
            schema_path = _resolve_optional_in_workspace(workspace, args.schema, "schema")
            baseline_path = _resolve_optional_in_workspace(workspace, args.baseline, "baseline")
            result = migrate_baseline_filename(
                workspace,
                contract,
                baseline_override=baseline_path,
                contract_path=contract_path,
                schema_path=schema_path,
            )
            print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False))
            return 0
        if args.command == "recover-baseline":
            schema_path = _resolve_optional_in_workspace(workspace, args.schema, "schema")
            baseline_path = _resolve_optional_in_workspace(workspace, args.baseline, "baseline")
            cleanup = cleanup_abandoned_candidates(
                workspace,
                baseline_override=baseline_path,
                remove_lock=args.remove_lock,
            )
            name_migration: dict[str, Any] | None = None
            if (
                not cleanup["active_publication"]
                and not cleanup["authority_conflict"]
                and cleanup.get("legacy_baseline_exists")
                and not cleanup.get("current_baseline_exists")
            ):
                try:
                    name_migration = migrate_baseline_filename(
                        workspace,
                        contract,
                        baseline_override=baseline_path,
                        contract_path=contract_path,
                        schema_path=schema_path,
                    )
                    cleanup["current_baseline_exists"] = True
                    cleanup["legacy_baseline_exists"] = False
                except ContractError as exc:
                    name_migration = {"migrated": False, "error": str(exc)}
            validation = load_and_validate_baseline(
                workspace,
                contract,
                baseline_override=baseline_path,
                contract_path=contract_path,
                schema_path=schema_path,
            )
            val_summary = dict(validation)
            val_summary.pop("baseline", None)
            result = {
                "version": 1,
                "cleanup": cleanup,
                "name_migration": name_migration,
                "validation": val_summary,
            }
            print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False))
            return 0 if validation["usable"] else 1
        raise ContractError(f"unknown command: {args.command}")
    except ContractError as exc:
        print(json.dumps({"operational_error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
