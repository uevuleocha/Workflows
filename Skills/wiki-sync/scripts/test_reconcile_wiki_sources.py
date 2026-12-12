#!/usr/bin/env python3
"""Regression tests for the wiki-sync coverage reconciliation and durable baseline helper."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from reconcile_wiki_sources import (
    BASELINE_DIR_RELATIVE,
    BASELINE_FILENAME,
    BASELINE_RELATIVE_PATH,
    LEGACY_BASELINE_FILENAME,
    LEGACY_BASELINE_RELATIVE_PATH,
    ContractError,
    _load_contract,
    build_inventory,
    capture_source_state,
    cleanup_abandoned_candidates,
    compare_with_baseline,
    load_and_validate_baseline,
    migrate_baseline_filename,
    publish_baseline,
    reconcile,
    seed_baseline_from_evidence,
    verify_source_immutability,
)


WORKSPACE_ROOT = Path(__file__).resolve().parents[3]
TEST_TMP_ROOT = WORKSPACE_ROOT / "tmp" / "test-reconcile-wiki-sources"


class ReconciliationFixture:
    def __init__(self) -> None:
        TEST_TMP_ROOT.mkdir(parents=True, exist_ok=True)
        self._temporary = tempfile.TemporaryDirectory(dir=str(TEST_TMP_ROOT))
        self.workspace = Path(self._temporary.name).resolve()
        (self.workspace / "Archive").mkdir()
        (self.workspace / "wiki" / "sources").mkdir(parents=True)
        self.schema_path = self.workspace / "wiki" / "wiki-schema.md"
        self.schema_path.write_text("# Wiki Schema\n\nInitial schema.\n", encoding="utf-8")
        self.contract_path = self.workspace / "coverage-contract.json"
        self.write_contract()

    def close(self) -> None:
        self._temporary.cleanup()

    def write_contract(self, **overrides: object) -> None:
        contract: dict[str, object] = {
            "version": 1,
            "case_sensitive_paths": True,
            "nested_workspace_markers": ["CLAUDE.md", "AGENTS.md", ".git"],
            "allowed_skip_reasons": ["schema-excluded", "user-deferred"],
            "source_roots": [
                {
                    "id": "archive",
                    "path": "Archive",
                    "identity_mode": "file",
                    "include": ["*.md", "**/*.md"],
                    "exclude": [],
                }
            ],
            "wiki": {
                "path": "wiki",
                "page_globs": ["*.md", "**/*.md"],
                "exclude": ["index.md", "log.md", "wiki-schema.md"],
                "provenance_field": "sources",
            },
        }
        contract.update(overrides)
        self.contract_path.write_text(json.dumps(contract, indent=2), encoding="utf-8")

    def source(self, relative: str, text: str = "source") -> Path:
        path = self.workspace / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def page(self, name: str, sources: list[str], block: bool = False) -> Path:
        path = self.workspace / "wiki" / "sources" / name
        if block:
            source_lines = "sources:\n" + "\n".join(f"  - {item}" for item in sources)
        else:
            source_lines = "sources: " + json.dumps(sources)
        path.write_text(f"---\ntype: source\n{source_lines}\n---\n", encoding="utf-8")
        return path

    def contract(self) -> dict[str, object]:
        return _load_contract(self.workspace, self.contract_path)

    def check(
        self,
        entries: list[dict[str, object]],
        *,
        scope: str = "workspace-full",
        root_id: str | None = None,
        source_ids: list[str] | None = None,
        claim: str = "none",
        phase: str = "before",
    ) -> tuple[dict[str, object], bool]:
        return reconcile(
            self.workspace,
            self.contract(),
            {"version": 1, "entries": entries},
            scope,
            root_id,
            source_ids or [],
            claim,
            phase,
        )


def tearDownModule() -> None:
    if TEST_TMP_ROOT.exists() and not any(TEST_TMP_ROOT.iterdir()):
        TEST_TMP_ROOT.rmdir()


class ReconcileWikiSourcesTests(unittest.TestCase):
    def setUp(self) -> None:
        self.fixture = ReconciliationFixture()

    def tearDown(self) -> None:
        self.fixture.close()

    @staticmethod
    def entry(identity: str, status: str, **extra: object) -> dict[str, object]:
        return {"identity": identity, "status": status, **extra}

    def test_new_source_after_last_sync_must_be_classified(self) -> None:
        self.fixture.source("Archive/known.md")
        self.fixture.page("known.md", ["Archive/known.md"])
        self.fixture.source("Archive/new.md")
        result, failed = self.fixture.check(
            [self.entry("archive:Archive/known.md", "represented-unchanged")]
        )
        self.assertTrue(failed)
        self.assertEqual(result["omissions"], ["archive:Archive/new.md"])

    def test_complete_manifest_allows_workspace_claim(self) -> None:
        self.fixture.source("Archive/known.md")
        self.fixture.source("Archive/new.md")
        self.fixture.page("known.md", ["Archive/known.md"])
        entries = [
            self.entry("archive:Archive/known.md", "represented-unchanged"),
            self.entry("archive:Archive/new.md", "new"),
        ]
        self.fixture.page("new.md", ["Archive/new.md"])
        result, failed = self.fixture.check(
            entries,
            claim="workspace-synced",
            phase="after",
        )
        self.assertFalse(failed)
        self.assertTrue(result["coverage_complete"])
        self.assertTrue(result["claim_allowed"])

    def test_renamed_source_explains_stale_provenance(self) -> None:
        self.fixture.source("Archive/new-name.md")
        self.fixture.page("old.md", ["Archive/old-name.md"])
        entry = self.entry(
            "archive:Archive/new-name.md",
            "changed",
            previous_paths=["Archive/old-name.md"],
        )
        result, failed = self.fixture.check([entry])
        self.assertFalse(failed)
        self.assertEqual(result["explained_stale_provenance"], ["Archive/old-name.md"])

    def test_after_phase_requires_renamed_provenance_to_be_repaired(self) -> None:
        self.fixture.source("Archive/new-name.md")
        self.fixture.page("old.md", ["Archive/old-name.md"])
        entry = self.entry(
            "archive:Archive/new-name.md",
            "changed",
            previous_paths=["Archive/old-name.md"],
        )
        result, failed = self.fixture.check([entry], phase="after")
        self.assertTrue(failed)
        self.assertEqual(result["unrepaired_stale_provenance"], ["Archive/old-name.md"])
        self.fixture.page("old.md", ["Archive/new-name.md"])
        repaired, repaired_failed = self.fixture.check(
            [entry],
            phase="after",
            claim="workspace-synced",
        )
        self.assertFalse(repaired_failed)
        self.assertEqual(repaired["unrepaired_stale_provenance"], [])

    def test_unexplained_stale_provenance_fails(self) -> None:
        self.fixture.source("Archive/new-name.md")
        self.fixture.page("old.md", ["Archive/old-name.md"])
        result, failed = self.fixture.check(
            [self.entry("archive:Archive/new-name.md", "new")]
        )
        self.assertTrue(failed)
        self.assertEqual(result["unexplained_stale_provenance"], ["Archive/old-name.md"])

    def test_retirable_pages_are_only_fully_stale_unmoved_pages(self) -> None:
        self.fixture.source("Archive/kept.md")
        self.fixture.source("Archive/moved-new.md")
        self.fixture.page("gone.md", ["Archive/gone-a.md", "Archive/gone-b.md"], block=True)
        self.fixture.page("mixed.md", ["Archive/kept.md", "Archive/gone-c.md"])
        self.fixture.page("moved.md", ["Archive/moved-old.md"])
        self.fixture.page("external.md", ["Archive/gone-d.md", "https://example.com/x"])
        self.fixture.page("other-root.md", ["Archive/gone-e.md", "Notes/elsewhere.md"])
        entries = [
            self.entry("archive:Archive/kept.md", "represented-unchanged"),
            self.entry(
                "archive:Archive/moved-new.md", "changed", previous_paths=["Archive/moved-old.md"]
            ),
        ]
        result, failed = self.fixture.check(entries)
        self.assertTrue(failed)
        self.assertEqual(result["retirable_pages"], ["wiki/sources/gone.md"])
        (self.fixture.workspace / "wiki/sources/gone.md").unlink()
        self.fixture.page("external.md", ["https://example.com/x"])
        self.fixture.page("mixed.md", ["Archive/kept.md"])
        self.fixture.page("other-root.md", ["Notes/elsewhere.md"])
        self.fixture.page("moved.md", ["Archive/moved-new.md"])
        after, after_failed = self.fixture.check(entries, phase="after", claim="workspace-synced")
        self.assertFalse(after_failed)
        self.assertEqual(after["retirable_pages"], [])

    def test_retirement_withholds_commented_case_variant_and_narrow_scope_pages(self) -> None:
        self.fixture.source("Archive/Live.md")
        (self.fixture.workspace / "wiki/sources/commented.md").write_text(
            "---\nsources:\n  - Archive/gone.md\n  # note\n  - Archive/Live.md # live\n---\n",
            encoding="utf-8",
        )
        self.fixture.page("case.md", ["Archive/live.md"])  # same file on Windows
        self.fixture.page("gone.md", ["Archive/gone-only.md"])
        self.fixture.source("Archive/North #4.md")  # real names contain " #"
        self.fixture.page("hash.md", ["Archive/North #4.md"], block=True)
        entries = [
            self.entry("archive:Archive/Live.md", "represented-unchanged"),
            self.entry("archive:Archive/North #4.md", "represented-unchanged"),
        ]
        result, _ = self.fixture.check(entries)
        expected = ["wiki/sources/gone.md"]
        if (self.fixture.workspace / "Archive/live.md").exists():
            self.assertEqual(result["retirable_pages"], expected)
        else:  # case-sensitive file system: case.md really cites a missing file
            self.assertEqual(result["retirable_pages"], ["wiki/sources/case.md", *expected])
        root, _ = self.fixture.check(entries, scope="root-full", root_id="archive")
        self.assertEqual(root["retirable_pages"], result["retirable_pages"])
        named, _ = self.fixture.check(entries, scope="named-source", source_ids=["archive:Archive/Live.md"])
        self.assertEqual(named["retirable_pages"], [])
        self.fixture.write_contract(case_sensitive_paths=False)
        self.fixture.source("Archive/New.md")
        self.fixture.page("moved.md", ["Archive/OLD.md"])
        (self.fixture.workspace / "wiki/sources/moved-note.md").write_text(
            "---\nsources:\n  - Archive/Old.md  # still here\n---\n", encoding="utf-8"
        )
        moved = self.entry("archive:Archive/New.md", "changed", previous_paths=["Archive/Old.md"])
        insensitive, _ = self.fixture.check([*entries, moved])
        self.assertNotIn("wiki/sources/moved.md", insensitive["retirable_pages"])
        self.assertNotIn("wiki/sources/moved-note.md", insensitive["retirable_pages"])

    def test_unreliable_timestamps_are_disclosed_as_uncertain(self) -> None:
        source = self.fixture.source("Archive/uncertain.md")
        self.fixture.page("uncertain.md", ["Archive/uncertain.md"])
        os.utime(source, (1, 1))
        entries = [self.entry("archive:Archive/uncertain.md", "uncertain")]
        result, failed = self.fixture.check(entries)
        self.assertFalse(failed)
        self.assertEqual(result["uncertain"], ["archive:Archive/uncertain.md"])
        claimed, claim_failed = self.fixture.check(entries, claim="workspace-synced")
        self.assertTrue(claim_failed)
        self.assertFalse(claimed["claim_allowed"])

    def test_nested_workspace_is_pruned_case_sensitively(self) -> None:
        self.fixture.source("Archive/in-scope.md")
        self.fixture.source("Archive/nested/CLAUDE.md")
        self.fixture.source("Archive/nested/hidden.md")
        self.fixture.source("Archive/lower/claude.md")
        inventory = build_inventory(self.fixture.workspace, self.fixture.contract())
        identities = {item["identity"] for item in inventory["eligible"]}
        self.assertIn("archive:Archive/in-scope.md", identities)
        self.assertIn("archive:Archive/lower/claude.md", identities)
        self.assertNotIn("archive:Archive/nested/hidden.md", identities)

    def test_historical_source_provenance_is_not_special_cased(self) -> None:
        identity = "archive:Archive/Historical/Summaries/1.) Session.md"
        self.fixture.source("Archive/Historical/Summaries/1.) Session.md")
        self.fixture.page(
            "session-history.md",
            ["Archive/Historical/Summaries/1.) Session.md"],
            block=True,
        )
        result, failed = self.fixture.check(
            [self.entry(identity, "represented-unchanged")]
        )
        self.assertFalse(failed)
        self.assertEqual(result["status_counts"]["represented-unchanged"], 1)

    def test_manually_truncated_manifest_fails(self) -> None:
        for name in ("one.md", "two.md", "three.md"):
            self.fixture.source(f"Archive/{name}")
        entries = [
            self.entry("archive:Archive/one.md", "new"),
            self.entry("archive:Archive/two.md", "new"),
        ]
        result, failed = self.fixture.check(entries)
        self.assertTrue(failed)
        self.assertEqual(result["omissions"], ["archive:Archive/three.md"])

    def test_named_source_cannot_claim_workspace_sync(self) -> None:
        self.fixture.source("Archive/one.md")
        self.fixture.page("one.md", ["Archive/one.md"])
        identity = "archive:Archive/one.md"
        result, failed = self.fixture.check(
            [self.entry(identity, "new")],
            scope="named-source",
            source_ids=[identity],
            claim="workspace-synced",
            phase="after",
        )
        self.assertTrue(failed)
        self.assertIn("workspace-synced claim requires workspace-full scope", result["claim_errors"])

    def test_named_source_can_make_only_scoped_claim(self) -> None:
        self.fixture.source("Archive/one.md")
        self.fixture.source("Archive/two.md")
        self.fixture.page("one.md", ["Archive/one.md"])
        identity = "archive:Archive/one.md"
        result, failed = self.fixture.check(
            [self.entry(identity, "new")],
            scope="named-source",
            source_ids=[identity],
            claim="scoped-synced",
            phase="after",
        )
        self.assertFalse(failed)
        self.assertTrue(result["claim_allowed"])

    def test_immediate_directory_identity_models_semantic_bundle(self) -> None:
        (self.fixture.workspace / "Skills").mkdir()
        self.fixture.source("Skills/wiki-sync/SKILL.md")
        self.fixture.source("Skills/wiki-sync/README.md")
        self.fixture.write_contract(
            source_roots=[
                {
                    "id": "skills",
                    "path": "Skills",
                    "identity_mode": "immediate-directory",
                    "include": ["*"],
                    "exclude": [],
                }
            ]
        )
        self.fixture.page("wiki-sync.md", ["Skills/wiki-sync/SKILL.md"])
        inventory = build_inventory(self.fixture.workspace, self.fixture.contract())
        self.assertEqual(len(inventory["eligible"]), 1)
        self.assertIn("skills:Skills/wiki-sync", inventory["represented"])

    def test_source_added_between_manifest_build_and_check_is_caught(self) -> None:
        self.fixture.source("Archive/first.md")
        manifest = [self.entry("archive:Archive/first.md", "new")]
        self.fixture.source("Archive/appeared-during-run.md")
        result, failed = self.fixture.check(manifest)
        self.assertTrue(failed)
        self.assertEqual(result["omissions"], ["archive:Archive/appeared-during-run.md"])

    def test_skipped_identity_requires_schema_supported_reason(self) -> None:
        self.fixture.source("Archive/deferred.md")
        valid = self.entry(
            "archive:Archive/deferred.md",
            "skipped",
            skip_reason="user-deferred",
        )
        result, failed = self.fixture.check([valid])
        self.assertFalse(failed)
        self.assertEqual(result["skipped"], ["archive:Archive/deferred.md"])
        invalid = dict(valid, skip_reason="invented-reason")
        invalid_result, invalid_failed = self.fixture.check([invalid])
        self.assertTrue(invalid_failed)
        self.assertTrue(any("invalid or missing skip_reason" in item for item in invalid_result["errors"]))

    def test_root_full_ignores_stale_provenance_in_another_root(self) -> None:
        (self.fixture.workspace / "Notes").mkdir()
        self.fixture.source("Archive/current.md")
        self.fixture.write_contract(
            source_roots=[
                {
                    "id": "archive",
                    "path": "Archive",
                    "identity_mode": "file",
                    "include": ["*.md", "**/*.md"],
                    "exclude": [],
                },
                {
                    "id": "notes",
                    "path": "Notes",
                    "identity_mode": "file",
                    "include": ["*.md", "**/*.md"],
                    "exclude": [],
                },
            ]
        )
        self.fixture.page("mixed.md", ["Archive/current.md", "Notes/missing.md"])
        result, failed = self.fixture.check(
            [self.entry("archive:Archive/current.md", "represented-unchanged")],
            scope="root-full",
            root_id="archive",
        )
        self.assertFalse(failed)
        self.assertEqual(result["out_of_scope_stale_provenance"], ["Notes/missing.md"])

    def test_cli_exit_codes_distinguish_findings_and_operational_failure(self) -> None:
        self.fixture.source("Archive/unclassified.md")
        manifest_path = self.fixture.workspace / "manifest.json"
        manifest_path.write_text(
            json.dumps({"version": 1, "entries": []}),
            encoding="utf-8",
        )
        script = Path(__file__).with_name("reconcile_wiki_sources.py")
        finding = subprocess.run(
            [
                sys.executable,
                "-X",
                "utf8",
                str(script),
                "check",
                "--workspace",
                str(self.fixture.workspace),
                "--contract",
                str(self.fixture.contract_path),
                "--manifest",
                str(manifest_path),
                "--scope",
                "workspace-full",
            ],
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(finding.returncode, 1)
        self.assertEqual(json.loads(finding.stdout)["omissions"], ["archive:Archive/unclassified.md"])
        self.assertEqual(finding.stderr, "")
        broken_contract = self.fixture.workspace / "broken-contract.json"
        broken_contract.write_text('{"version": 99}', encoding="utf-8")
        operational = subprocess.run(
            [
                sys.executable,
                "-X",
                "utf8",
                str(script),
                "inventory",
                "--workspace",
                str(self.fixture.workspace),
                "--contract",
                str(broken_contract),
            ],
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(operational.returncode, 2)
        self.assertEqual(operational.stdout, "")
        self.assertIn("operational_error", json.loads(operational.stderr))

    # -----------------------------------------------------------------------
    # Durable Baseline Retention Tests (Prompt 41)
    # -----------------------------------------------------------------------

    def _setup_skills_plus_archive(self) -> None:
        (self.fixture.workspace / "Skills").mkdir(exist_ok=True)
        self.fixture.write_contract(
            source_roots=[
                {
                    "id": "skills",
                    "path": "Skills",
                    "identity_mode": "immediate-directory",
                    "include": ["*"],
                    "exclude": [],
                },
                {
                    "id": "archive",
                    "path": "Archive",
                    "identity_mode": "file",
                    "include": ["*", "**/*"],
                    "exclude": ["**/latest.json", "Historical/Evidence/Wiki Syncs/**"],
                },
            ]
        )

    def test_two_run_baseline_reuse_after_tmp_scratch_removal(self) -> None:
        self._setup_skills_plus_archive()
        self.fixture.source("Skills/alpha/SKILL.md", "# Alpha Skill\n")
        self.fixture.source("Skills/alpha/README.md", "Alpha readme.\n")
        self.fixture.source("Archive/Live/Plans/1.) Plan_active.md", "# Plan 1\n")
        self.fixture.source("Archive/Historical/Evidence/Other/1.) Note.md", "# Evidence Note\n")

        # Run 1: No baseline yet; scratch evidence stored in workspace tmp/run-1
        run1_tmp = self.fixture.workspace / "tmp" / "run-1"
        run1_tmp.mkdir(parents=True)
        before_state = capture_source_state(self.fixture.workspace, self.fixture.contract())
        (run1_tmp / "source-before.json").write_text(json.dumps(before_state), encoding="utf-8")

        comp1 = compare_with_baseline(
            self.fixture.workspace,
            self.fixture.contract(),
            contract_path=self.fixture.contract_path,
        )
        self.assertEqual(comp1["baseline_status"], "missing")
        self.assertFalse(comp1["baseline_usable"])
        self.assertEqual(comp1["eligible_count"], 3)
        self.assertEqual(comp1["baseline_reused_count"], 0)
        self.assertEqual(comp1["semantic_read_required_count"], 3)
        self.assertEqual(comp1["semantic_reads_avoided_count"], 0)

        # Synthesize pages in Run 1
        self.fixture.page("alpha.md", ["Skills/alpha/SKILL.md"])
        self.fixture.page("plan-1.md", ["Archive/Live/Plans/1.) Plan_active.md"])
        self.fixture.page("evidence-note.md", ["Archive/Historical/Evidence/Other/1.) Note.md"])

        pub1 = publish_baseline(
            self.fixture.workspace,
            self.fixture.contract(),
            comp1["manifest"],
            before_source_state=before_state,
            expected_parent_sha256="none",
            contract_path=self.fixture.contract_path,
        )
        self.assertTrue(pub1["published"])
        self.assertEqual(pub1["baseline_sequence"], 1)
        self.assertEqual(pub1["baseline_path"], BASELINE_RELATIVE_PATH)

        # Delete disposable tmp/run-1 scratch directory completely
        shutil.rmtree(run1_tmp)
        self.assertFalse(run1_tmp.exists())

        # Run 2: Unchanged sources; reuses durable baseline without tmp/run-1
        before_state_2 = capture_source_state(self.fixture.workspace, self.fixture.contract())
        comp2 = compare_with_baseline(
            self.fixture.workspace,
            self.fixture.contract(),
            contract_path=self.fixture.contract_path,
        )
        self.assertEqual(comp2["baseline_status"], "valid")
        self.assertTrue(comp2["baseline_usable"])
        self.assertEqual(comp2["eligible_count"], 3)
        self.assertEqual(comp2["status_counts"]["represented-unchanged"], 3)
        self.assertEqual(comp2["baseline_reused_count"], 3)
        self.assertEqual(comp2["semantic_read_required_count"], 0)
        self.assertEqual(comp2["semantic_reads_avoided_count"], 3)

        # Publish Run 2 replacement and confirm only one current-baseline.json exists
        pub2 = publish_baseline(
            self.fixture.workspace,
            self.fixture.contract(),
            comp2["manifest"],
            before_source_state=before_state_2,
            expected_parent_sha256=comp2["parent_baseline_sha256"],
            expected_sequence=1,
            contract_path=self.fixture.contract_path,
        )
        self.assertEqual(pub2["baseline_sequence"], 2)
        baseline_dir = self.fixture.workspace / BASELINE_DIR_RELATIVE
        files_in_baseline_dir = [p.name for p in baseline_dir.iterdir()]
        self.assertEqual(files_in_baseline_dir, [BASELINE_FILENAME])

    def test_baseline_directory_excluded_in_archive_only_and_skills_plus_archive_layouts(self) -> None:
        # 1. Archive-only layout with wildcard include ["*", "**/*"] and empty exclude []
        self.fixture.write_contract(
            source_roots=[
                {
                    "id": "archive",
                    "path": "Archive",
                    "identity_mode": "file",
                    "include": ["*", "**/*"],
                    "exclude": [],
                }
            ]
        )
        self.fixture.source("Archive/Live/Doc.md", "# Doc\n")
        self.fixture.source("Archive/Historical/Evidence/Benchmarks/result.json", '{"ok": true}\n')

        before_state = capture_source_state(self.fixture.workspace, self.fixture.contract())
        comp = compare_with_baseline(
            self.fixture.workspace,
            self.fixture.contract(),
            contract_path=self.fixture.contract_path,
        )
        self.fixture.page("doc.md", ["Archive/Live/Doc.md"])
        self.fixture.page("bench.md", ["Archive/Historical/Evidence/Benchmarks/result.json"])
        publish_baseline(
            self.fixture.workspace,
            self.fixture.contract(),
            comp["manifest"],
            before_source_state=before_state,
            contract_path=self.fixture.contract_path,
        )
        # Also drop an abandoned candidate file inside Archive/Historical/Evidence/Wiki Syncs/
        (self.fixture.workspace / BASELINE_DIR_RELATIVE / ".current-baseline.candidate.99999999.tmp").write_text(
            "{}", encoding="utf-8"
        )

        inv_archive_only = build_inventory(self.fixture.workspace, self.fixture.contract())
        eligible_archive_only = {item["identity"] for item in inv_archive_only["eligible"]}
        self.assertEqual(
            eligible_archive_only,
            {
                "archive:Archive/Live/Doc.md",
                "archive:Archive/Historical/Evidence/Benchmarks/result.json",
            },
        )
        state_archive_only = capture_source_state(self.fixture.workspace, self.fixture.contract())
        self.assertNotIn(BASELINE_RELATIVE_PATH, state_archive_only["files"])
        self.assertIn("Archive/Historical/Evidence/Benchmarks/result.json", state_archive_only["files"])

        # 2. Skills-plus-Archive layout
        self._setup_skills_plus_archive()
        self.fixture.source("Skills/demo/SKILL.md", "# Demo\n")
        self.fixture.page("demo.md", ["Skills/demo/SKILL.md"])
        inv_both = build_inventory(self.fixture.workspace, self.fixture.contract())
        eligible_both = {item["identity"] for item in inv_both["eligible"]}
        self.assertEqual(
            eligible_both,
            {
                "skills:Skills/demo",
                "archive:Archive/Live/Doc.md",
                "archive:Archive/Historical/Evidence/Benchmarks/result.json",
            },
        )

    def test_additions_edits_deletions_moves_and_bundle_changes_classified_accurately(self) -> None:
        self._setup_skills_plus_archive()
        self.fixture.source("Skills/alpha/SKILL.md", "# Alpha v1\n")
        self.fixture.source("Skills/beta/SKILL.md", "# Beta v1\n")
        self.fixture.source("Archive/keep.md", "Keep unchanged\n")
        self.fixture.source("Archive/edit.md", "Edit v1\n")
        self.fixture.source("Archive/move-me.md", "Move payload exact bytes\n")
        self.fixture.source("Archive/delete-me.md", "Delete payload\n")

        self.fixture.page("alpha.md", ["Skills/alpha/SKILL.md"])
        self.fixture.page("beta.md", ["Skills/beta/SKILL.md"])
        self.fixture.page("keep.md", ["Archive/keep.md"])
        self.fixture.page("edit.md", ["Archive/edit.md"])
        self.fixture.page("move.md", ["Archive/move-me.md"])
        self.fixture.page("delete.md", ["Archive/delete-me.md"])

        initial_entries = [
            self.entry("skills:Skills/alpha", "new"),
            self.entry("skills:Skills/beta", "new"),
            self.entry("archive:Archive/keep.md", "new"),
            self.entry("archive:Archive/edit.md", "new"),
            self.entry("archive:Archive/move-me.md", "new"),
            self.entry("archive:Archive/delete-me.md", "new"),
        ]
        before_init = capture_source_state(self.fixture.workspace, self.fixture.contract())
        publish_baseline(
            self.fixture.workspace,
            self.fixture.contract(),
            {"version": 1, "entries": initial_entries},
            before_source_state=before_init,
            expected_parent_sha256="none",
            expected_sequence=0,
            contract_path=self.fixture.contract_path,
        )

        # Apply mutations:
        # 1. Add new file inside Skills/alpha bundle (bundle membership change)
        self.fixture.source("Skills/alpha/scripts/helper.py", "print('hi')\n")
        # 2. Edit existing file in Skills/beta bundle (bundle content edit)
        self.fixture.source("Skills/beta/SKILL.md", "# Beta v2 edited\n")
        # 3. Edit Archive/edit.md
        self.fixture.source("Archive/edit.md", "Edit v2 changed\n")
        # 4. Move Archive/move-me.md -> Archive/moved-here.md
        (self.fixture.workspace / "Archive" / "move-me.md").unlink()
        self.fixture.source("Archive/moved-here.md", "Move payload exact bytes\n")
        # 5. Delete Archive/delete-me.md and remove its wiki page
        (self.fixture.workspace / "Archive" / "delete-me.md").unlink()
        (self.fixture.workspace / "wiki" / "sources" / "delete.md").unlink()
        # 6. Add brand-new Archive/added.md
        self.fixture.source("Archive/added.md", "Brand new source\n")

        comp = compare_with_baseline(
            self.fixture.workspace,
            self.fixture.contract(),
            contract_path=self.fixture.contract_path,
        )
        by_id = {item["identity"]: item for item in comp["classifications"]}

        self.assertEqual(by_id["archive:Archive/keep.md"]["status"], "represented-unchanged")
        self.assertTrue(by_id["archive:Archive/keep.md"]["baseline_reused"])

        self.assertEqual(by_id["skills:Skills/alpha"]["status"], "changed")
        self.assertEqual(by_id["skills:Skills/alpha"]["change_kind"], "bundle_membership_changed")

        self.assertEqual(by_id["skills:Skills/beta"]["status"], "changed")
        self.assertEqual(by_id["skills:Skills/beta"]["change_kind"], "content_edited")

        self.assertEqual(by_id["archive:Archive/edit.md"]["status"], "changed")
        self.assertEqual(by_id["archive:Archive/edit.md"]["change_kind"], "content_edited")

        self.assertEqual(by_id["archive:Archive/moved-here.md"]["status"], "changed")
        self.assertEqual(by_id["archive:Archive/moved-here.md"]["change_kind"], "moved_or_renamed")
        self.assertEqual(
            by_id["archive:Archive/moved-here.md"]["previous_paths"],
            ["Archive/move-me.md"],
        )

        self.assertEqual(by_id["archive:Archive/added.md"]["status"], "new")
        self.assertIn("archive:Archive/delete-me.md", comp["deleted_identities"])
        self.assertEqual(comp["baseline_reused_count"], 1)
        self.assertEqual(comp["semantic_read_required_count"], 5)

        # Verify generated manifest passes before-phase reconciliation check!
        recon_before, failed_before = reconcile(
            self.fixture.workspace,
            self.fixture.contract(),
            comp["manifest"],
            scope="workspace-full",
            root_id=None,
            source_ids=[],
            claim="none",
            phase="before",
        )
        self.assertFalse(failed_before, recon_before)

    def test_schema_and_policy_changes_invalidate_baseline_reuse_safely(self) -> None:
        self.fixture.source("Archive/one.md", "One\n")
        self.fixture.page("one.md", ["Archive/one.md"])
        before_1 = capture_source_state(self.fixture.workspace, self.fixture.contract())
        publish_baseline(
            self.fixture.workspace,
            self.fixture.contract(),
            {"version": 1, "entries": [self.entry("archive:Archive/one.md", "new")]},
            before_source_state=before_1,
            expected_parent_sha256="none",
            expected_sequence=0,
            contract_path=self.fixture.contract_path,
        )

        # 1. Modify wiki/wiki-schema.md
        self.fixture.schema_path.write_text("# Wiki Schema\n\nAmended schema rules.\n", encoding="utf-8")
        comp_schema = compare_with_baseline(
            self.fixture.workspace,
            self.fixture.contract(),
            contract_path=self.fixture.contract_path,
        )
        self.assertEqual(comp_schema["baseline_status"], "stale-policy")
        self.assertFalse(comp_schema["baseline_usable"])
        self.assertEqual(comp_schema["status_counts"]["uncertain"], 1)
        self.assertEqual(comp_schema["baseline_reused_count"], 0)

        # Reseed baseline with updated schema
        before_2 = capture_source_state(self.fixture.workspace, self.fixture.contract())
        publish_baseline(
            self.fixture.workspace,
            self.fixture.contract(),
            {
                "version": 1,
                "parent_baseline_sha256": comp_schema["parent_baseline_sha256"],
                "parent_baseline_sequence": comp_schema["parent_baseline_sequence"],
                "entries": [self.entry("archive:Archive/one.md", "changed")],
            },
            before_source_state=before_2,
            contract_path=self.fixture.contract_path,
        )
        self.assertTrue(
            compare_with_baseline(
                self.fixture.workspace,
                self.fixture.contract(),
                contract_path=self.fixture.contract_path,
            )["baseline_usable"]
        )

        # 2. Modify coverage-contract.json source policy
        self.fixture.write_contract(
            allowed_skip_reasons=["schema-excluded", "user-deferred", "new-skip-code"]
        )
        comp_policy = compare_with_baseline(
            self.fixture.workspace,
            self.fixture.contract(),
            contract_path=self.fixture.contract_path,
        )
        self.assertEqual(comp_policy["baseline_status"], "stale-policy")
        self.assertFalse(comp_policy["baseline_usable"])
        self.assertEqual(comp_policy["status_counts"]["uncertain"], 1)
        self.assertEqual(comp_policy["baseline_reused_count"], 0)

    def test_corrupt_incompatible_and_wrong_workspace_baselines_fall_back_and_reseed(self) -> None:
        self.fixture.source("Archive/doc.md", "Doc content\n")
        self.fixture.page("doc.md", ["Archive/doc.md"])
        baseline_file = self.fixture.workspace / BASELINE_RELATIVE_PATH
        baseline_file.parent.mkdir(parents=True, exist_ok=True)

        # Case 1: Corrupt non-JSON baseline
        baseline_file.write_text("{not valid json", encoding="utf-8")
        comp_corrupt = compare_with_baseline(
            self.fixture.workspace,
            self.fixture.contract(),
            contract_path=self.fixture.contract_path,
        )
        self.assertEqual(comp_corrupt["baseline_status"], "corrupt")
        self.assertFalse(comp_corrupt["baseline_usable"])
        self.assertEqual(comp_corrupt["status_counts"]["uncertain"], 1)

        # Case 2: Incompatible version
        baseline_file.write_text(
            json.dumps({"format": "wiki-sync-baseline", "version": 99}),
            encoding="utf-8",
        )
        comp_incompat = compare_with_baseline(
            self.fixture.workspace,
            self.fixture.contract(),
            contract_path=self.fixture.contract_path,
        )
        self.assertEqual(comp_incompat["baseline_status"], "incompatible")
        self.assertFalse(comp_incompat["baseline_usable"])
        self.assertEqual(comp_incompat["status_counts"]["uncertain"], 1)

        # Publish a valid baseline first, then tamper with workspace identity
        before_valid = capture_source_state(self.fixture.workspace, self.fixture.contract())
        publish_baseline(
            self.fixture.workspace,
            self.fixture.contract(),
            {
                "version": 1,
                "parent_baseline_sha256": comp_incompat["parent_baseline_sha256"],
                "parent_baseline_sequence": comp_incompat["parent_baseline_sequence"],
                "entries": [self.entry("archive:Archive/doc.md", "new")],
            },
            before_source_state=before_valid,
            contract_path=self.fixture.contract_path,
        )
        valid_payload = json.loads(baseline_file.read_text(encoding="utf-8"))

        # Case 3: Wrong workspace
        wrong_ws = json.loads(json.dumps(valid_payload))
        wrong_ws["workspace"]["resolved_path"] = "C:/Other/Workspace"
        wrong_ws["workspace"]["workspace_id"] = "0" * 64
        baseline_file.write_text(json.dumps(wrong_ws), encoding="utf-8")
        comp_wrong_ws = compare_with_baseline(
            self.fixture.workspace,
            self.fixture.contract(),
            contract_path=self.fixture.contract_path,
        )
        self.assertEqual(comp_wrong_ws["baseline_status"], "wrong-workspace")
        self.assertFalse(comp_wrong_ws["baseline_usable"])
        self.assertEqual(comp_wrong_ws["status_counts"]["uncertain"], 1)

        # Case 4: Partial-scope payload in baseline file
        partial_payload = json.loads(json.dumps(valid_payload))
        partial_payload["reconciliation"]["scope"] = "root-full"
        baseline_file.write_text(json.dumps(partial_payload), encoding="utf-8")
        comp_partial = compare_with_baseline(
            self.fixture.workspace,
            self.fixture.contract(),
            contract_path=self.fixture.contract_path,
        )
        self.assertEqual(comp_partial["baseline_status"], "partial-scope")
        self.assertFalse(comp_partial["baseline_usable"])

        # Fallback run reseeds a valid baseline cleanly
        before_reseed = capture_source_state(self.fixture.workspace, self.fixture.contract())
        reseeded = publish_baseline(
            self.fixture.workspace,
            self.fixture.contract(),
            {
                "version": 1,
                "parent_baseline_sha256": comp_partial["parent_baseline_sha256"],
                "parent_baseline_sequence": comp_partial["parent_baseline_sequence"],
                "entries": [self.entry("archive:Archive/doc.md", "changed")],
            },
            before_source_state=before_reseed,
            contract_path=self.fixture.contract_path,
        )
        self.assertTrue(reseeded["published"])
        comp_after_reseed = compare_with_baseline(
            self.fixture.workspace,
            self.fixture.contract(),
            contract_path=self.fixture.contract_path,
        )
        self.assertEqual(comp_after_reseed["baseline_status"], "valid")
        self.assertTrue(comp_after_reseed["baseline_usable"])
        self.assertEqual(comp_after_reseed["baseline_reused_count"], 1)

    def test_failed_interrupted_partial_and_concurrent_runs_preserve_valid_baseline(self) -> None:
        self.fixture.source("Archive/a.md", "Alpha\n")
        self.fixture.source("Archive/b.md", "Beta\n")
        self.fixture.page("a.md", ["Archive/a.md"])
        self.fixture.page("b.md", ["Archive/b.md"])
        manifest_v1 = {
            "version": 1,
            "entries": [
                self.entry("archive:Archive/a.md", "new"),
                self.entry("archive:Archive/b.md", "new"),
            ],
        }
        before_initial = capture_source_state(self.fixture.workspace, self.fixture.contract())
        pub1 = publish_baseline(
            self.fixture.workspace,
            self.fixture.contract(),
            manifest_v1,
            before_source_state=before_initial,
            expected_parent_sha256="none",
            expected_sequence=0,
            contract_path=self.fixture.contract_path,
        )
        baseline_path = self.fixture.workspace / BASELINE_RELATIVE_PATH
        original_bytes = baseline_path.read_bytes()
        original_sha = pub1["baseline_sha256"]
        before_v2 = capture_source_state(self.fixture.workspace, self.fixture.contract())

        # 1. Partial-scope execution (root-full / named-source) cannot overwrite baseline
        with self.assertRaises(ContractError):
            publish_baseline(
                self.fixture.workspace,
                self.fixture.contract(),
                {"version": 1, "entries": [self.entry("archive:Archive/a.md", "represented-unchanged")]},
                scope="root-full",
                claim="root-synced",
                before_source_state=before_v2,
                expected_parent_sha256=original_sha,
                expected_sequence=1,
                contract_path=self.fixture.contract_path,
            )
        self.assertEqual(baseline_path.read_bytes(), original_bytes)

        # 2. Failed verification (e.g. uncertain identity or missing provenance) cannot overwrite baseline
        with self.assertRaises(ContractError):
            publish_baseline(
                self.fixture.workspace,
                self.fixture.contract(),
                {
                    "version": 1,
                    "entries": [
                        self.entry("archive:Archive/a.md", "uncertain"),
                        self.entry("archive:Archive/b.md", "represented-unchanged"),
                    ],
                },
                before_source_state=before_v2,
                expected_parent_sha256=original_sha,
                expected_sequence=1,
                contract_path=self.fixture.contract_path,
            )
        self.assertEqual(baseline_path.read_bytes(), original_bytes)

        # 3. Failed source-immutability check (source modified during sync) refuses publication
        before_state = capture_source_state(self.fixture.workspace, self.fixture.contract())
        self.fixture.source("Archive/a.md", "Alpha mutated during sync!\n")
        with self.assertRaises(ContractError):
            publish_baseline(
                self.fixture.workspace,
                self.fixture.contract(),
                manifest_v1,
                before_source_state=before_state,
                expected_parent_sha256=original_sha,
                expected_sequence=1,
                contract_path=self.fixture.contract_path,
            )
        self.assertEqual(baseline_path.read_bytes(), original_bytes)
        self.fixture.source("Archive/a.md", "Alpha\n")

        # 4. Interrupted publication before atomic replace leaves valid baseline intact
        def interrupt_before_replace(candidate: Path, target: Path) -> None:
            self.assertTrue(candidate.is_file())
            self.assertTrue(target.is_file())
            raise RuntimeError("simulated crash before os.replace")

        with self.assertRaises(RuntimeError):
            publish_baseline(
                self.fixture.workspace,
                self.fixture.contract(),
                manifest_v1,
                before_source_state=before_v2,
                expected_parent_sha256=original_sha,
                expected_sequence=1,
                contract_path=self.fixture.contract_path,
                _before_replace_hook=interrupt_before_replace,
            )
        self.assertEqual(baseline_path.read_bytes(), original_bytes)

        # 5. Simulated os.replace failure leaves valid baseline intact and cleans up candidate/lock
        def failing_replace(candidate: Path, target: Path) -> None:
            raise ContractError("simulated atomic replace failure")

        with self.assertRaises(ContractError):
            publish_baseline(
                self.fixture.workspace,
                self.fixture.contract(),
                manifest_v1,
                before_source_state=before_v2,
                expected_parent_sha256=original_sha,
                expected_sequence=1,
                contract_path=self.fixture.contract_path,
                _replace_func=failing_replace,
            )
        self.assertEqual(baseline_path.read_bytes(), original_bytes)
        self.assertEqual(
            [p.name for p in baseline_path.parent.iterdir()],
            [BASELINE_FILENAME],
        )

        # 6. Concurrent stale candidate publication is rejected after a newer run advances the baseline
        pub2 = publish_baseline(
            self.fixture.workspace,
            self.fixture.contract(),
            manifest_v1,
            before_source_state=before_v2,
            expected_parent_sha256=original_sha,
            expected_sequence=1,
            contract_path=self.fixture.contract_path,
        )
        self.assertEqual(pub2["baseline_sequence"], 2)
        newer_bytes = baseline_path.read_bytes()

        with self.assertRaises(ContractError):
            publish_baseline(
                self.fixture.workspace,
                self.fixture.contract(),
                manifest_v1,
                before_source_state=before_v2,
                expected_parent_sha256=original_sha,
                expected_sequence=1,
                contract_path=self.fixture.contract_path,
            )
        self.assertEqual(baseline_path.read_bytes(), newer_bytes)

    def test_seed_from_evidence_verifies_origin_and_current_source_equality(self) -> None:
        self.fixture.source("Archive/seed.md", "Seed source\n")
        self.fixture.page("seed.md", ["Archive/seed.md"])
        ev_dir = self.fixture.workspace / "tmp" / "wiki-sync-seed-test"
        ev_dir.mkdir(parents=True)

        state = capture_source_state(self.fixture.workspace, self.fixture.contract())
        manifest = {"version": 1, "entries": [self.entry("archive:Archive/seed.md", "new")]}
        gate_after, failed = reconcile(
            self.fixture.workspace,
            self.fixture.contract(),
            manifest,
            scope="workspace-full",
            root_id=None,
            source_ids=[],
            claim="workspace-synced",
            phase="after",
        )
        self.assertFalse(failed)
        (ev_dir / "gate-after.json").write_text(json.dumps(gate_after), encoding="utf-8")
        (ev_dir / "verification.json").write_text(
            json.dumps({"source_immutability": True}), encoding="utf-8"
        )
        (ev_dir / "manifest-after.json").write_text(json.dumps(manifest), encoding="utf-8")
        (ev_dir / "source-after.json").write_text(json.dumps(state["files"]), encoding="utf-8")

        # If a new source was added after the evidence was captured, seeding is refused
        extra = self.fixture.source("Archive/new-after-evidence.md", "Drifted\n")
        refused = seed_baseline_from_evidence(
            self.fixture.workspace,
            self.fixture.contract(),
            ev_dir,
            contract_path=self.fixture.contract_path,
        )
        self.assertFalse(refused["seeded"])
        self.assertIn("Archive/new-after-evidence.md", refused["added_files"])
        self.assertFalse((self.fixture.workspace / BASELINE_RELATIVE_PATH).exists())

        # Remove the drifted file; now current sources match retained evidence and seeding succeeds
        extra.unlink()
        seeded = seed_baseline_from_evidence(
            self.fixture.workspace,
            self.fixture.contract(),
            ev_dir,
            contract_path=self.fixture.contract_path,
        )
        self.assertTrue(seeded["seeded"])
        self.assertEqual(seeded["baseline_sequence"], 1)
        self.assertTrue((self.fixture.workspace / BASELINE_RELATIVE_PATH).is_file())

    def test_matching_source_hash_does_not_waive_missing_wiki_provenance(self) -> None:
        self.fixture.source("Archive/a.md", "Alpha\n")
        self.fixture.source("Archive/b.md", "Beta\n")
        self.fixture.page("a.md", ["Archive/a.md"])
        self.fixture.page("b.md", ["Archive/b.md"])
        before_state = capture_source_state(self.fixture.workspace, self.fixture.contract())
        publish_baseline(
            self.fixture.workspace,
            self.fixture.contract(),
            {
                "version": 1,
                "entries": [
                    self.entry("archive:Archive/a.md", "new"),
                    self.entry("archive:Archive/b.md", "new"),
                ],
            },
            before_source_state=before_state,
            expected_parent_sha256="none",
            expected_sequence=0,
            contract_path=self.fixture.contract_path,
        )

        # Delete wiki page b.md while leaving Archive/b.md bytes untouched
        (self.fixture.workspace / "wiki" / "sources" / "b.md").unlink()
        comp = compare_with_baseline(
            self.fixture.workspace,
            self.fixture.contract(),
            contract_path=self.fixture.contract_path,
        )
        by_id = {item["identity"]: item for item in comp["classifications"]}
        self.assertEqual(by_id["archive:Archive/a.md"]["status"], "represented-unchanged")
        self.assertEqual(by_id["archive:Archive/b.md"]["status"], "new")
        self.assertFalse(by_id["archive:Archive/b.md"]["baseline_reused"])
        self.assertTrue(by_id["archive:Archive/b.md"]["semantic_read_required"])

    def test_baseline_cli_subcommands_end_to_end(self) -> None:
        self.fixture.source("Archive/cli.md", "CLI test\n")
        script = Path(__file__).with_name("reconcile_wiki_sources.py")
        tmp_dir = self.fixture.workspace / "tmp" / "cli-run"
        tmp_dir.mkdir(parents=True)
        before_file = tmp_dir / "before.json"
        manifest_file = tmp_dir / "manifest.json"

        # 1. capture-state
        cap = subprocess.run(
            [
                sys.executable,
                "-X",
                "utf8",
                str(script),
                "capture-state",
                "--workspace",
                str(self.fixture.workspace),
                "--contract",
                str(self.fixture.contract_path),
                "--output",
                str(before_file),
            ],
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(cap.returncode, 0, cap.stderr)

        # 2. compare-baseline (first run -> missing baseline)
        comp1 = subprocess.run(
            [
                sys.executable,
                "-X",
                "utf8",
                str(script),
                "compare-baseline",
                "--workspace",
                str(self.fixture.workspace),
                "--contract",
                str(self.fixture.contract_path),
                "--manifest-out",
                str(manifest_file),
            ],
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(comp1.returncode, 0, comp1.stderr)
        comp1_data = json.loads(comp1.stdout)
        self.assertEqual(comp1_data["baseline_status"], "missing")

        # Synthesize wiki page and publish-baseline
        self.fixture.page("cli.md", ["Archive/cli.md"])
        pub = subprocess.run(
            [
                sys.executable,
                "-X",
                "utf8",
                str(script),
                "publish-baseline",
                "--workspace",
                str(self.fixture.workspace),
                "--contract",
                str(self.fixture.contract_path),
                "--manifest",
                str(manifest_file),
                "--before-state",
                str(before_file),
                "--expected-parent-sha256",
                "none",
            ],
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(pub.returncode, 0, pub.stderr)
        pub_data = json.loads(pub.stdout)
        self.assertTrue(pub_data["published"])

        # Remove tmp_dir and run validate-baseline + compare-baseline + recover-baseline
        shutil.rmtree(tmp_dir)
        (self.fixture.workspace / BASELINE_DIR_RELATIVE / ".current-baseline.candidate.99999999.tmp").write_text(
            "abandoned", encoding="utf-8"
        )
        rec = subprocess.run(
            [
                sys.executable,
                "-X",
                "utf8",
                str(script),
                "recover-baseline",
                "--workspace",
                str(self.fixture.workspace),
                "--contract",
                str(self.fixture.contract_path),
            ],
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(rec.returncode, 0, rec.stderr)
        rec_data = json.loads(rec.stdout)
        self.assertEqual(len(rec_data["cleanup"]["removed_candidates"]), 1)
        self.assertEqual(rec_data["validation"]["status"], "valid")

    def test_publish_baseline_rejects_omitted_before_state_and_omitted_parent_expectations_api_and_cli(self) -> None:
        self.fixture.source("Archive/a.md", "Alpha v1\n")
        script = Path(__file__).with_name("reconcile_wiki_sources.py")
        tmp_dir = self.fixture.workspace / "tmp" / "gate-test"
        tmp_dir.mkdir(parents=True)

        before_1 = capture_source_state(self.fixture.workspace, self.fixture.contract())
        comp1 = compare_with_baseline(
            self.fixture.workspace,
            self.fixture.contract(),
            contract_path=self.fixture.contract_path,
        )
        self.fixture.page("a.md", ["Archive/a.md"])

        # 1. API: omitted before_source_state fails closed
        with self.assertRaises(ContractError):
            publish_baseline(
                self.fixture.workspace,
                self.fixture.contract(),
                comp1["manifest"],
                expected_parent_sha256="none",
                expected_sequence=0,
                contract_path=self.fixture.contract_path,
            )

        # 2. API: manual manifest without parent fields and omitted expected_parent_sha256/expected_sequence fails closed
        manual_manifest = {"version": 1, "entries": [self.entry("archive:Archive/a.md", "new")]}
        with self.assertRaises(ContractError):
            publish_baseline(
                self.fixture.workspace,
                self.fixture.contract(),
                manual_manifest,
                before_source_state=before_1,
                contract_path=self.fixture.contract_path,
            )

        # 3. CLI: omitted --before-state fails closed with exit 2
        manifest_path = tmp_dir / "manifest.json"
        manifest_path.write_text(json.dumps(comp1["manifest"]), encoding="utf-8")
        cli_no_before = subprocess.run(
            [
                sys.executable,
                "-X",
                "utf8",
                str(script),
                "publish-baseline",
                "--workspace",
                str(self.fixture.workspace),
                "--contract",
                str(self.fixture.contract_path),
                "--manifest",
                str(manifest_path),
            ],
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(cli_no_before.returncode, 2)
        self.assertIn("before-state", json.loads(cli_no_before.stderr)["operational_error"])

        # 4. CLI: manual manifest without bound parent expectations and no --expected-* flags fails closed with exit 2
        manual_manifest_path = tmp_dir / "manual-manifest.json"
        manual_manifest_path.write_text(json.dumps(manual_manifest), encoding="utf-8")
        before_path = tmp_dir / "before.json"
        before_path.write_text(json.dumps(before_1), encoding="utf-8")
        cli_no_parent = subprocess.run(
            [
                sys.executable,
                "-X",
                "utf8",
                str(script),
                "publish-baseline",
                "--workspace",
                str(self.fixture.workspace),
                "--contract",
                str(self.fixture.contract_path),
                "--manifest",
                str(manual_manifest_path),
                "--before-state",
                str(before_path),
            ],
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(cli_no_parent.returncode, 2)
        self.assertIn("parent baseline expectation", json.loads(cli_no_parent.stderr)["operational_error"])
        self.assertFalse((self.fixture.workspace / BASELINE_RELATIVE_PATH).exists())

    def test_publish_baseline_rejects_edited_source_masked_as_represented_unchanged_api_and_cli(self) -> None:
        # Exact reproduction of Codex Feedback 2 Finding 1A
        self.fixture.source("Archive/a.md", "Alpha v1\n")
        script = Path(__file__).with_name("reconcile_wiki_sources.py")
        tmp_dir = self.fixture.workspace / "tmp" / "finding-1a"
        tmp_dir.mkdir(parents=True)

        before_1 = capture_source_state(self.fixture.workspace, self.fixture.contract())
        comp_1 = compare_with_baseline(
            self.fixture.workspace,
            self.fixture.contract(),
            contract_path=self.fixture.contract_path,
        )
        self.fixture.page("a.md", ["Archive/a.md"])
        pub_1 = publish_baseline(
            self.fixture.workspace,
            self.fixture.contract(),
            comp_1["manifest"],
            before_source_state=before_1,
            contract_path=self.fixture.contract_path,
        )
        self.assertEqual(pub_1["baseline_sequence"], 1)
        baseline_path = self.fixture.workspace / BASELINE_RELATIVE_PATH
        seq1_bytes = baseline_path.read_bytes()

        # Edit source without updating wiki page
        self.fixture.source("Archive/a.md", "Alpha v2 silently edited without updating wiki!\n")
        forged_manifest = {
            "version": 1,
            "parent_baseline_sha256": pub_1["baseline_sha256"],
            "parent_baseline_sequence": 1,
            "entries": [self.entry("archive:Archive/a.md", "represented-unchanged")],
        }
        forged_manifest_path = tmp_dir / "forged-manifest.json"
        forged_manifest_path.write_text(json.dumps(forged_manifest), encoding="utf-8")

        # 1. CLI invocation with workspace, contract, and represented-unchanged manifest only -> fails closed!
        cli_omitted = subprocess.run(
            [
                sys.executable,
                "-X",
                "utf8",
                str(script),
                "publish-baseline",
                "--workspace",
                str(self.fixture.workspace),
                "--contract",
                str(self.fixture.contract_path),
                "--manifest",
                str(forged_manifest_path),
            ],
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(cli_omitted.returncode, 2)
        self.assertEqual(baseline_path.read_bytes(), seq1_bytes)

        # 2. Even if caller captures a fresh before-state AFTER the edit and passes --before-state,
        # publish-baseline STILL rejects the represented-unchanged claim because source hash != parent baseline hash!
        before_after_edit = capture_source_state(self.fixture.workspace, self.fixture.contract())
        before_after_edit_path = tmp_dir / "before-after-edit.json"
        before_after_edit_path.write_text(json.dumps(before_after_edit), encoding="utf-8")
        with self.assertRaises(ContractError):
            publish_baseline(
                self.fixture.workspace,
                self.fixture.contract(),
                forged_manifest,
                before_source_state=before_after_edit,
                expected_parent_sha256=pub_1["baseline_sha256"],
                expected_sequence=1,
                contract_path=self.fixture.contract_path,
            )
        cli_with_before = subprocess.run(
            [
                sys.executable,
                "-X",
                "utf8",
                str(script),
                "publish-baseline",
                "--workspace",
                str(self.fixture.workspace),
                "--contract",
                str(self.fixture.contract_path),
                "--manifest",
                str(forged_manifest_path),
                "--before-state",
                str(before_after_edit_path),
            ],
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(cli_with_before.returncode, 2)
        self.assertIn("represented-unchanged", json.loads(cli_with_before.stderr)["operational_error"])
        self.assertEqual(baseline_path.read_bytes(), seq1_bytes)

        # 3. Next comparison detects the edited source and requires a semantic read (zero false reuse)
        comp_next = compare_with_baseline(
            self.fixture.workspace,
            self.fixture.contract(),
            contract_path=self.fixture.contract_path,
        )
        self.assertEqual(comp_next["parent_baseline_sequence"], 1)
        self.assertEqual(comp_next["status_counts"]["changed"], 1)
        self.assertEqual(comp_next["baseline_reused_count"], 0)
        self.assertEqual(comp_next["semantic_read_required_count"], 1)

    def test_publish_baseline_rejects_stale_comparison_manifest_without_explicit_parent_args_api_and_cli(self) -> None:
        # Exact reproduction of Codex Feedback 2 Finding 1B
        self.fixture.source("Archive/a.md", "Alpha v1\n")
        script = Path(__file__).with_name("reconcile_wiki_sources.py")
        tmp_dir = self.fixture.workspace / "tmp" / "finding-1b"
        tmp_dir.mkdir(parents=True)

        before_1 = capture_source_state(self.fixture.workspace, self.fixture.contract())
        comp_1 = compare_with_baseline(
            self.fixture.workspace,
            self.fixture.contract(),
            contract_path=self.fixture.contract_path,
        )
        self.fixture.page("a.md", ["Archive/a.md"])
        pub_1 = publish_baseline(
            self.fixture.workspace,
            self.fixture.contract(),
            comp_1["manifest"],
            before_source_state=before_1,
            contract_path=self.fixture.contract_path,
        )
        self.assertEqual(pub_1["baseline_sequence"], 1)

        # Comparison A loads sequence 1
        before_stale = capture_source_state(self.fixture.workspace, self.fixture.contract())
        comp_stale = compare_with_baseline(
            self.fixture.workspace,
            self.fixture.contract(),
            contract_path=self.fixture.contract_path,
        )
        self.assertEqual(comp_stale["parent_baseline_sequence"], 1)
        stale_manifest_path = tmp_dir / "stale-manifest.json"
        stale_manifest_path.write_text(json.dumps(comp_stale["manifest"]), encoding="utf-8")

        # Another publication advances the baseline to sequence 2
        pub_2 = publish_baseline(
            self.fixture.workspace,
            self.fixture.contract(),
            comp_stale["manifest"],
            before_source_state=before_stale,
            contract_path=self.fixture.contract_path,
        )
        self.assertEqual(pub_2["baseline_sequence"], 2)
        baseline_path = self.fixture.workspace / BASELINE_RELATIVE_PATH
        seq2_bytes = baseline_path.read_bytes()

        # Attempt to publish the stale comparison manifest (from sequence 1) without explicit parent args
        # Fails even if before-state was re-captured at sequence 2 because manifest binds sequence 1!
        before_fresh_seq2 = capture_source_state(self.fixture.workspace, self.fixture.contract())
        before_fresh_path = tmp_dir / "before-seq2.json"
        before_fresh_path.write_text(json.dumps(before_fresh_seq2), encoding="utf-8")

        with self.assertRaises(ContractError):
            publish_baseline(
                self.fixture.workspace,
                self.fixture.contract(),
                comp_stale["manifest"],
                before_source_state=before_fresh_seq2,
                contract_path=self.fixture.contract_path,
            )

        cli_stale = subprocess.run(
            [
                sys.executable,
                "-X",
                "utf8",
                str(script),
                "publish-baseline",
                "--workspace",
                str(self.fixture.workspace),
                "--contract",
                str(self.fixture.contract_path),
                "--manifest",
                str(stale_manifest_path),
                "--before-state",
                str(before_fresh_path),
            ],
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(cli_stale.returncode, 2)
        self.assertIn("concurrent baseline publication detected", json.loads(cli_stale.stderr)["operational_error"])
        self.assertEqual(baseline_path.read_bytes(), seq2_bytes)

    def test_recovery_preserves_active_publisher_candidate_and_lock_while_cleaning_abandoned(self) -> None:
        # Exact reproduction of Codex Feedback 2 Finding 2
        self.fixture.source("Archive/a.md", "Alpha v1\n")
        script = Path(__file__).with_name("reconcile_wiki_sources.py")

        before_1 = capture_source_state(self.fixture.workspace, self.fixture.contract())
        comp_1 = compare_with_baseline(
            self.fixture.workspace,
            self.fixture.contract(),
            contract_path=self.fixture.contract_path,
        )
        self.fixture.page("a.md", ["Archive/a.md"])
        pub_1 = publish_baseline(
            self.fixture.workspace,
            self.fixture.contract(),
            comp_1["manifest"],
            before_source_state=before_1,
            contract_path=self.fixture.contract_path,
        )
        self.assertEqual(pub_1["baseline_sequence"], 1)

        baseline_dir = self.fixture.workspace / BASELINE_DIR_RELATIVE
        dead_candidate = baseline_dir / ".current-baseline.candidate.99999999-dead.tmp"
        dead_candidate.write_text('{"abandoned": true}\n', encoding="utf-8")

        before_2 = capture_source_state(self.fixture.workspace, self.fixture.contract())
        comp_2 = compare_with_baseline(
            self.fixture.workspace,
            self.fixture.contract(),
            contract_path=self.fixture.contract_path,
        )
        hook_invoked = False

        def recovery_during_active_publish(candidate: Path, target: Path) -> None:
            nonlocal hook_invoked
            hook_invoked = True
            lock_file = baseline_dir / ".current-baseline.lock"
            self.assertTrue(lock_file.is_file())
            self.assertTrue(candidate.is_file())
            self.assertTrue(dead_candidate.is_file())

            # 1. Direct Python API call to cleanup_abandoned_candidates(remove_lock=True) while lock is active
            cleanup_api = cleanup_abandoned_candidates(
                self.fixture.workspace,
                remove_lock=True,
            )
            self.assertTrue(cleanup_api["active_publication"])
            self.assertEqual(
                cleanup_api["removed_candidates"],
                [dead_candidate.relative_to(self.fixture.workspace).as_posix()],
            )
            self.assertIn(
                candidate.relative_to(self.fixture.workspace).as_posix(),
                cleanup_api["preserved_candidates"],
            )
            self.assertEqual(cleanup_api["removed_locks"], [])
            self.assertIn(
                lock_file.relative_to(self.fixture.workspace).as_posix(),
                cleanup_api["preserved_locks"],
            )
            self.assertTrue(candidate.is_file())
            self.assertTrue(lock_file.is_file())
            self.assertFalse(dead_candidate.exists())

            # 2. Subprocess CLI call to recover-baseline --remove-lock while publisher lock is active
            rec_cli = subprocess.run(
                [
                    sys.executable,
                    "-X",
                    "utf8",
                    str(script),
                    "recover-baseline",
                    "--workspace",
                    str(self.fixture.workspace),
                    "--contract",
                    str(self.fixture.contract_path),
                    "--remove-lock",
                ],
                check=False,
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertEqual(rec_cli.returncode, 0, rec_cli.stderr)
            rec_payload = json.loads(rec_cli.stdout)
            self.assertTrue(rec_payload["cleanup"]["active_publication"])
            self.assertEqual(rec_payload["cleanup"]["removed_candidates"], [])
            self.assertIn(
                candidate.relative_to(self.fixture.workspace).as_posix(),
                rec_payload["cleanup"]["preserved_candidates"],
            )
            self.assertEqual(rec_payload["cleanup"]["removed_locks"], [])
            self.assertTrue(candidate.is_file())
            self.assertTrue(lock_file.is_file())

        pub_2 = publish_baseline(
            self.fixture.workspace,
            self.fixture.contract(),
            comp_2["manifest"],
            before_source_state=before_2,
            contract_path=self.fixture.contract_path,
            _before_replace_hook=recovery_during_active_publish,
        )
        self.assertTrue(hook_invoked)
        self.assertTrue(pub_2["published"])
        self.assertEqual(pub_2["baseline_sequence"], 2)
        self.assertEqual([p.name for p in baseline_dir.iterdir()], [BASELINE_FILENAME])

        # 3. Verify that an abandoned lock and candidate from a dead PID ARE removed when no live publisher owns them
        crashed_lock = baseline_dir / ".current-baseline.lock"
        crashed_cand = baseline_dir / ".current-baseline.candidate.99999999-crashed.tmp"
        crashed_lock.write_text(
            json.dumps({"version": 1, "pid": 99999999, "candidate_name": crashed_cand.name}) + "\n",
            encoding="utf-8",
        )
        crashed_cand.write_text('{"crashed": true}\n', encoding="utf-8")
        cleanup_dead = cleanup_abandoned_candidates(
            self.fixture.workspace,
            remove_lock=True,
        )
        self.assertFalse(cleanup_dead["active_publication"])
        self.assertEqual(
            cleanup_dead["removed_candidates"],
            [crashed_cand.relative_to(self.fixture.workspace).as_posix()],
        )
        self.assertEqual(
            cleanup_dead["removed_locks"],
            [crashed_lock.relative_to(self.fixture.workspace).as_posix()],
        )
        self.assertEqual([p.name for p in baseline_dir.iterdir()], [BASELINE_FILENAME])

    def test_numbered_canonical_naming_and_legacy_filename_migration_preserves_lineage(self) -> None:
        self.assertEqual(BASELINE_FILENAME, "1.) current-baseline.json")
        self.assertEqual(
            BASELINE_RELATIVE_PATH,
            "Archive/Historical/Evidence/Wiki Syncs/1.) current-baseline.json",
        )
        self.fixture.source("Archive/a.md", "Alpha\n")
        self.fixture.source("Archive/b.md", "Beta\n")
        script = Path(__file__).with_name("reconcile_wiki_sources.py")

        before_1 = capture_source_state(self.fixture.workspace, self.fixture.contract())
        comp_1 = compare_with_baseline(
            self.fixture.workspace,
            self.fixture.contract(),
            contract_path=self.fixture.contract_path,
        )
        self.fixture.page("a.md", ["Archive/a.md"])
        self.fixture.page("b.md", ["Archive/b.md"])
        pub_1 = publish_baseline(
            self.fixture.workspace,
            self.fixture.contract(),
            comp_1["manifest"],
            before_source_state=before_1,
            contract_path=self.fixture.contract_path,
        )
        canonical_path = self.fixture.workspace / BASELINE_RELATIVE_PATH
        legacy_path = self.fixture.workspace / LEGACY_BASELINE_RELATIVE_PATH
        self.assertTrue(canonical_path.is_file())
        self.assertFalse(legacy_path.exists())
        seq1_bytes = canonical_path.read_bytes()
        seq1_sha = pub_1["baseline_sha256"]

        # Simulate a pre-existing unnumbered legacy baseline (current-baseline.json)
        os.replace(canonical_path, legacy_path)
        self.assertFalse(canonical_path.exists())
        self.assertTrue(legacy_path.is_file())

        # 1. load_and_validate_baseline and compare_with_baseline recognize legacy current-baseline.json
        val_legacy = load_and_validate_baseline(
            self.fixture.workspace,
            self.fixture.contract(),
            contract_path=self.fixture.contract_path,
        )
        self.assertEqual(val_legacy["status"], "valid")
        self.assertTrue(val_legacy["usable"])
        self.assertTrue(val_legacy["legacy_filename_detected"])
        self.assertEqual(val_legacy["loaded_from_path"], LEGACY_BASELINE_RELATIVE_PATH)
        self.assertEqual(val_legacy["baseline_path"], BASELINE_RELATIVE_PATH)
        self.assertEqual(val_legacy["file_sha256"], seq1_sha)
        self.assertEqual(val_legacy["sequence"], 1)

        comp_legacy = compare_with_baseline(
            self.fixture.workspace,
            self.fixture.contract(),
            contract_path=self.fixture.contract_path,
        )
        self.assertTrue(comp_legacy["legacy_filename_detected"])
        self.assertEqual(comp_legacy["baseline_reused_count"], 2)
        self.assertEqual(comp_legacy["semantic_read_required_count"], 0)

        # 2. CLI migrate-baseline-name adopts 1.) current-baseline.json without resetting lineage or mutating bytes
        mig_cli = subprocess.run(
            [
                sys.executable,
                "-X",
                "utf8",
                str(script),
                "migrate-baseline-name",
                "--workspace",
                str(self.fixture.workspace),
                "--contract",
                str(self.fixture.contract_path),
            ],
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(mig_cli.returncode, 0, mig_cli.stderr)
        mig_data = json.loads(mig_cli.stdout)
        self.assertTrue(mig_data["migrated"])
        self.assertFalse(mig_data["already_canonical"])
        self.assertEqual(mig_data["previous_path"], LEGACY_BASELINE_RELATIVE_PATH)
        self.assertEqual(mig_data["baseline_path"], BASELINE_RELATIVE_PATH)
        self.assertEqual(mig_data["baseline_sha256"], seq1_sha)
        self.assertEqual(mig_data["baseline_sequence"], 1)
        self.assertTrue(canonical_path.is_file())
        self.assertFalse(legacy_path.exists())
        self.assertEqual(canonical_path.read_bytes(), seq1_bytes)
        self.assertEqual([p.name for p in canonical_path.parent.iterdir()], [BASELINE_FILENAME])

        # Idempotent second call reports already_canonical
        mig_again = migrate_baseline_filename(
            self.fixture.workspace,
            self.fixture.contract(),
            contract_path=self.fixture.contract_path,
        )
        self.assertFalse(mig_again["migrated"])
        self.assertTrue(mig_again["already_canonical"])

        # 3. Direct publish_baseline upgrade from legacy current-baseline.json advances to sequence 2 and leaves one authority
        os.replace(canonical_path, legacy_path)
        before_2 = capture_source_state(self.fixture.workspace, self.fixture.contract())
        comp_2 = compare_with_baseline(
            self.fixture.workspace,
            self.fixture.contract(),
            contract_path=self.fixture.contract_path,
        )
        pub_2 = publish_baseline(
            self.fixture.workspace,
            self.fixture.contract(),
            comp_2["manifest"],
            before_source_state=before_2,
            contract_path=self.fixture.contract_path,
        )
        self.assertTrue(pub_2["published"])
        self.assertEqual(pub_2["baseline_path"], BASELINE_RELATIVE_PATH)
        self.assertEqual(pub_2["baseline_sequence"], 2)
        self.assertEqual(pub_2["parent_baseline_sha256"], seq1_sha)
        self.assertTrue(canonical_path.is_file())
        self.assertFalse(legacy_path.exists())
        self.assertEqual([p.name for p in canonical_path.parent.iterdir()], [BASELINE_FILENAME])

    def test_conflicting_old_and_new_baseline_filenames_fail_closed_and_recovery_coordination(self) -> None:
        self.fixture.source("Archive/a.md", "Alpha\n")
        script = Path(__file__).with_name("reconcile_wiki_sources.py")

        before_1 = capture_source_state(self.fixture.workspace, self.fixture.contract())
        comp_1 = compare_with_baseline(
            self.fixture.workspace,
            self.fixture.contract(),
            contract_path=self.fixture.contract_path,
        )
        self.fixture.page("a.md", ["Archive/a.md"])
        pub_1 = publish_baseline(
            self.fixture.workspace,
            self.fixture.contract(),
            comp_1["manifest"],
            before_source_state=before_1,
            contract_path=self.fixture.contract_path,
        )
        canonical_path = self.fixture.workspace / BASELINE_RELATIVE_PATH
        legacy_path = self.fixture.workspace / LEGACY_BASELINE_RELATIVE_PATH
        canonical_bytes = canonical_path.read_bytes()

        # Create conflicting legacy file alongside canonical file
        legacy_path.write_bytes(canonical_bytes)
        self.assertTrue(canonical_path.is_file() and legacy_path.is_file())

        # 1. load_and_validate_baseline and compare_with_baseline detect conflict and refuse reuse
        val_conflict = load_and_validate_baseline(
            self.fixture.workspace,
            self.fixture.contract(),
            contract_path=self.fixture.contract_path,
        )
        self.assertEqual(val_conflict["status"], "conflict")
        self.assertFalse(val_conflict["usable"])

        comp_conflict = compare_with_baseline(
            self.fixture.workspace,
            self.fixture.contract(),
            contract_path=self.fixture.contract_path,
        )
        self.assertEqual(comp_conflict["baseline_status"], "conflict")
        self.assertFalse(comp_conflict["baseline_usable"])
        self.assertEqual(comp_conflict["status_counts"]["uncertain"], 1)

        # 2. capture_source_state, publish_baseline, migrate_baseline_filename, and seed_baseline_from_evidence fail closed
        with self.assertRaises(ContractError):
            capture_source_state(self.fixture.workspace, self.fixture.contract())
        with self.assertRaises(ContractError):
            migrate_baseline_filename(
                self.fixture.workspace,
                self.fixture.contract(),
                contract_path=self.fixture.contract_path,
            )
        with self.assertRaises(ContractError):
            publish_baseline(
                self.fixture.workspace,
                self.fixture.contract(),
                comp_1["manifest"],
                before_source_state=before_1,
                expected_parent_sha256=pub_1["baseline_sha256"],
                expected_sequence=1,
                contract_path=self.fixture.contract_path,
            )
        ev_dir = self.fixture.workspace / "tmp" / "ev"
        ev_dir.mkdir(parents=True)
        with self.assertRaises(ContractError):
            seed_baseline_from_evidence(
                self.fixture.workspace,
                self.fixture.contract(),
                ev_dir,
                contract_path=self.fixture.contract_path,
            )

        # 3. CLI recover-baseline reports conflict and exits 1 without deleting either file
        rec_conflict = subprocess.run(
            [
                sys.executable,
                "-X",
                "utf8",
                str(script),
                "recover-baseline",
                "--workspace",
                str(self.fixture.workspace),
                "--contract",
                str(self.fixture.contract_path),
            ],
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(rec_conflict.returncode, 1)
        rec_conflict_data = json.loads(rec_conflict.stdout)
        self.assertTrue(rec_conflict_data["cleanup"]["authority_conflict"])
        self.assertEqual(rec_conflict_data["validation"]["status"], "conflict")
        self.assertTrue(canonical_path.is_file() and legacy_path.is_file())

        # 4. Resolve conflict to legacy only; test interrupted migration and concurrent lock protection
        canonical_path.unlink()
        lock_path = canonical_path.parent / ".current-baseline.lock"
        lock_path.write_text(json.dumps({"version": 1, "pid": os.getpid()}) + "\n", encoding="utf-8")
        with self.assertRaises(ContractError):
            migrate_baseline_filename(
                self.fixture.workspace,
                self.fixture.contract(),
                contract_path=self.fixture.contract_path,
            )
        lock_path.unlink()

        def abort_before_rename(src: Path, dst: Path) -> None:
            self.assertTrue(src.is_file())
            self.assertFalse(dst.exists())
            raise RuntimeError("simulated interruption before legacy rename")

        with self.assertRaises(RuntimeError):
            migrate_baseline_filename(
                self.fixture.workspace,
                self.fixture.contract(),
                contract_path=self.fixture.contract_path,
                _before_rename_hook=abort_before_rename,
            )
        self.assertTrue(legacy_path.is_file())
        self.assertFalse(canonical_path.exists())
        self.assertFalse(lock_path.exists())

        # recover-baseline automatically adopts legacy current-baseline.json to 1.) current-baseline.json when no lock is active
        rec_adopt = subprocess.run(
            [
                sys.executable,
                "-X",
                "utf8",
                str(script),
                "recover-baseline",
                "--workspace",
                str(self.fixture.workspace),
                "--contract",
                str(self.fixture.contract_path),
            ],
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(rec_adopt.returncode, 0, rec_adopt.stderr)
        rec_adopt_data = json.loads(rec_adopt.stdout)
        self.assertTrue(rec_adopt_data["name_migration"]["migrated"])
        self.assertEqual(rec_adopt_data["validation"]["status"], "valid")
        self.assertTrue(canonical_path.is_file())
        self.assertFalse(legacy_path.exists())

    def test_policy_consistent_snapshots_honor_file_includes_excludes_bundles_nested_and_baseline_dir(self) -> None:
        # Configure Archive (file), Tools/Sources (file, *.cs only), and Skills (immediate-directory bundle)
        (self.fixture.workspace / "Tools" / "Sources" / "Ind").mkdir(parents=True)
        (self.fixture.workspace / "Skills" / "skill-alpha" / "scripts").mkdir(parents=True)
        (self.fixture.workspace / "Skills" / "skill-alpha" / "agents").mkdir(parents=True)
        (self.fixture.workspace / "Skills" / "skill-alpha" / "__pycache__").mkdir(parents=True)
        (self.fixture.workspace / "Skills" / "ignored-bundle").mkdir(parents=True)
        (self.fixture.workspace / "Archive" / "subws").mkdir(parents=True)

        # Policy-covered files
        self.fixture.source("Archive/doc.md", "# Doc\n")
        self.fixture.source("Tools/Sources/Ind/Bot.cs", "public class Bot {}\n")
        self.fixture.source("Skills/skill-alpha/SKILL.md", "---\nname: skill-alpha\n---\n")
        self.fixture.source("Skills/skill-alpha/scripts/helper.py", "print('ok')\n")
        self.fixture.source("Skills/skill-alpha/agents/openai.yaml", "display_name: Alpha\n")
        self.fixture.source("Skills/skill-alpha/config.json", '{"v": 1}\n')

        # Out-of-policy files that must NOT be in inventory or capture_source_state
        self.fixture.source("Archive/ignored.txt", "excluded by glob\n")
        self.fixture.source("Archive/subws/CLAUDE.md", "# Nested workspace marker\n")
        self.fixture.source("Archive/subws/nested.md", "# Inside nested workspace\n")
        self.fixture.source(f"{BASELINE_DIR_RELATIVE}/1.) current-baseline.json", "{}\n")
        self.fixture.source(f"{BASELINE_DIR_RELATIVE}/current-baseline.json", "{}\n")
        self.fixture.source("Tools/Sources/Ind/Bot.sln", "Visual Studio Solution\n")
        self.fixture.source("Tools/Sources/Ind/Bot.csproj", "<Project/>\n")
        self.fixture.source("Tools/Sources/Ind/.vscode/tasks.json", "{}\n")
        self.fixture.source("Tools/Sources/Ind/bin/Debug/Bot.cs", "compiled\n")
        self.fixture.source("Skills/skill-alpha/__pycache__/helper.cpython-312.pyc", "bytecode\n")
        self.fixture.source("Skills/ignored-bundle/SKILL.md", "not matching skill-* include\n")
        self.fixture.source("Skills/README.md", "loose file at immediate-directory root\n")

        contract = {
            "version": 1,
            "case_sensitive_paths": True,
            "nested_workspace_markers": ["CLAUDE.md", "AGENTS.md", ".git"],
            "allowed_skip_reasons": ["schema-excluded"],
            "source_roots": [
                {
                    "id": "archive",
                    "path": "Archive",
                    "identity_mode": "file",
                    "include": ["*", "**/*"],
                    "exclude": ["**/ignored.txt"],
                },
                {
                    "id": "sources",
                    "path": "Tools/Sources",
                    "identity_mode": "file",
                    "include": ["**/*.cs"],
                    "exclude": ["**/bin/**", "**/obj/**"],
                },
                {
                    "id": "skills",
                    "path": "Skills",
                    "identity_mode": "immediate-directory",
                    "include": ["skill-*"],
                    "exclude": ["**/__pycache__/**"],
                },
            ],
            "wiki": {
                "path": "wiki",
                "page_globs": ["**/*.md"],
                "exclude": ["wiki-schema.md"],
                "provenance_field": "sources",
            },
        }
        self.fixture.contract_path.write_text(json.dumps(contract, indent=2) + "\n", encoding="utf-8")

        # Clean out the dummy baseline files created above so capture_source_state sees a clean baseline dir
        (self.fixture.workspace / BASELINE_RELATIVE_PATH).unlink()
        (self.fixture.workspace / LEGACY_BASELINE_RELATIVE_PATH).unlink()

        inv = build_inventory(self.fixture.workspace, contract)
        state = capture_source_state(self.fixture.workspace, contract)

        expected_identities = [
            "archive:Archive/doc.md",
            "skills:Skills/skill-alpha",
            "sources:Tools/Sources/Ind/Bot.cs",
        ]
        expected_files = [
            "Archive/doc.md",
            "Skills/skill-alpha/ agents/openai.yaml".replace(" ", ""),
            "Skills/skill-alpha/config.json",
            "Skills/skill-alpha/scripts/helper.py",
            "Skills/skill-alpha/SKILL.md",
            "Tools/Sources/Ind/Bot.cs",
        ]
        self.assertEqual([e["identity"] for e in inv["eligible"]], expected_identities)
        self.assertEqual(state["identity_count"], 3)
        self.assertEqual(state["file_count"], 6)
        self.assertEqual(sorted(state["files"].keys()), sorted(expected_files))

        # Editing an out-of-policy file (.sln / .csproj) does not trigger source immutability failure
        self.fixture.source("Tools/Sources/Ind/Bot.sln", "Modified solution file\n")
        after_out_of_policy = capture_source_state(self.fixture.workspace, contract)
        imm_ok = verify_source_immutability(state, after_out_of_policy)
        self.assertTrue(imm_ok["immutable"])

        # Editing a bundle member with a non-.cs extension (.yaml) IS caught by source immutability
        self.fixture.source("Skills/skill-alpha/agents/openai.yaml", "display_name: Alpha v2\n")
        after_bundle_edit = capture_source_state(self.fixture.workspace, contract)
        imm_fail = verify_source_immutability(state, after_bundle_edit)
        self.assertFalse(imm_fail["immutable"])
        self.assertEqual(imm_fail["modified"], ["Skills/skill-alpha/agents/openai.yaml"])
        self.assertEqual(imm_fail["modified_identities"], ["skills:Skills/skill-alpha"])

    def test_first_baseline_legacy_seed_with_represented_unchanged_and_new_entries_and_subsequent_reuse(self) -> None:
        # Reproduce the exact Ecosystem legacy seed scenario:
        # - Tools/Sources has include: ["**/*.cs"] alongside .sln and .csproj files on disk
        # - Legacy evidence has 330-style represented-unchanged + new entries and only eligible files in source-after.json
        (self.fixture.workspace / "Tools" / "Sources" / "Ind").mkdir(parents=True)
        self.fixture.source("Archive/old-doc.md", "# Old Doc\n")
        self.fixture.source("Archive/new-idea.md", "# New Idea\n")
        self.fixture.source("Tools/Sources/Ind/Bot.cs", "public class Bot {}\n")
        self.fixture.source("Tools/Sources/Ind/Bot.sln", "Solution\n")
        self.fixture.source("Tools/Sources/Ind/Bot.csproj", "<Project/>\n")

        self.fixture.page("old-doc.md", ["Archive/old-doc.md"])
        self.fixture.page("new-idea.md", ["Archive/new-idea.md"])
        self.fixture.page("bot.md", ["Tools/Sources/Ind/Bot.cs"])

        contract = {
            "version": 1,
            "case_sensitive_paths": True,
            "nested_workspace_markers": ["CLAUDE.md", "AGENTS.md", ".git"],
            "allowed_skip_reasons": ["schema-excluded"],
            "source_roots": [
                {
                    "id": "archive",
                    "path": "Archive",
                    "identity_mode": "file",
                    "include": ["*", "**/*"],
                    "exclude": [],
                },
                {
                    "id": "sources",
                    "path": "Tools/Sources",
                    "identity_mode": "file",
                    "include": ["**/*.cs"],
                    "exclude": ["**/bin/**", "**/obj/**"],
                },
            ],
            "wiki": {
                "path": "wiki",
                "page_globs": ["**/*.md"],
                "exclude": ["wiki-schema.md"],
                "provenance_field": "sources",
            },
        }
        self.fixture.contract_path.write_text(json.dumps(contract, indent=2) + "\n", encoding="utf-8")

        state = capture_source_state(self.fixture.workspace, contract)
        self.assertEqual(state["file_count"], 3)

        ev_dir = self.fixture.workspace / "tmp" / "wiki-sync-20261029"
        ev_dir.mkdir(parents=True)
        legacy_snapshot = {
            path: {"sha256": meta["sha256"], "size": meta["size"], "mtime_ns": 1785236996405675100}
            for path, meta in state["files"].items()
        }
        manifest_after = {
            "version": 1,
            "entries": [
                {"identity": "archive:Archive/old-doc.md", "status": "represented-unchanged"},
                {"identity": "archive:Archive/new-idea.md", "status": "new"},
                {"identity": "sources:Tools/Sources/Ind/Bot.cs", "status": "represented-unchanged"},
            ],
        }
        gate_after, failed = reconcile(
            self.fixture.workspace,
            contract,
            manifest_after,
            scope="workspace-full",
            root_id=None,
            source_ids=[],
            claim="workspace-synced",
            phase="after",
        )
        self.assertFalse(failed)

        (ev_dir / "baseline-before.json").write_text(json.dumps(legacy_snapshot, indent=2), encoding="utf-8")
        (ev_dir / "baseline-after.json").write_text(json.dumps(legacy_snapshot, indent=2), encoding="utf-8")
        (ev_dir / "source-after.json").write_text(json.dumps(legacy_snapshot, indent=2), encoding="utf-8")
        (ev_dir / "manifest-after.json").write_text(json.dumps(manifest_after, indent=2), encoding="utf-8")
        (ev_dir / "gate-after.json").write_text(json.dumps(gate_after, indent=2), encoding="utf-8")
        (ev_dir / "verification.json").write_text(
            json.dumps({"source_immutability": True, "source_count": 3}, indent=2),
            encoding="utf-8",
        )
        ev_Snapshot_before = {p.name: p.read_bytes() for p in ev_dir.iterdir() if p.is_file()}

        # Ordinary publish_baseline WITHOUT a parent baseline STILL rejects represented-unchanged entries
        with self.assertRaises(ContractError):
            publish_baseline(
                self.fixture.workspace,
                contract,
                manifest_after,
                before_source_state=state,
                expected_parent_sha256="none",
                expected_sequence=0,
                contract_path=self.fixture.contract_path,
            )

        # CLI seed-baseline succeeds and creates 1.) current-baseline.json at sequence 1
        script = Path(__file__).with_name("reconcile_wiki_sources.py")
        seed_cli = subprocess.run(
            [
                sys.executable,
                "-X",
                "utf8",
                str(script),
                "seed-baseline",
                "--workspace",
                str(self.fixture.workspace),
                "--contract",
                str(self.fixture.contract_path),
                "--evidence-dir",
                str(ev_dir),
            ],
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(seed_cli.returncode, 0, seed_cli.stderr)
        seed_res = json.loads(seed_cli.stdout)
        self.assertTrue(seed_res["seeded"])
        self.assertEqual(seed_res["baseline_path"], BASELINE_RELATIVE_PATH)
        self.assertEqual(seed_res["baseline_sequence"], 1)
        self.assertEqual(seed_res["eligible_count"], 3)
        self.assertEqual(seed_res["source_file_count"], 3)

        # Original legacy evidence files in tmp/wiki-sync-20261029 were not modified or relabeled
        ev_snapshot_after = {p.name: p.read_bytes() for p in ev_dir.iterdir() if p.is_file()}
        self.assertEqual(ev_Snapshot_before, ev_snapshot_after)

        # Calling seed-baseline again now that a durable baseline exists is refused
        seed_again = seed_baseline_from_evidence(
            self.fixture.workspace,
            contract,
            ev_dir,
            contract_path=self.fixture.contract_path,
        )
        self.assertFalse(seed_again["seeded"])
        self.assertIn("already exists", seed_again["reason"])

        # Remove tmp evidence and verify routine unchanged reuse
        shutil.rmtree(ev_dir)
        comp_next = compare_with_baseline(
            self.fixture.workspace,
            contract,
            contract_path=self.fixture.contract_path,
        )
        self.assertEqual(comp_next["baseline_status"], "valid")
        self.assertTrue(comp_next["baseline_usable"])
        self.assertEqual(comp_next["baseline_reused_count"], 3)
        self.assertEqual(comp_next["semantic_read_required_count"], 0)
        self.assertEqual(comp_next["semantic_reads_avoided_count"], 3)

    def test_legacy_seed_rejects_drift_missing_incomplete_incompatible_and_failed_evidence(self) -> None:
        self.fixture.source("Archive/a.md", "Alpha\n")
        self.fixture.page("a.md", ["Archive/a.md"])
        contract = self.fixture.contract()
        state = capture_source_state(self.fixture.workspace, contract)
        manifest = {"version": 1, "entries": [self.entry("archive:Archive/a.md", "represented-unchanged")]}
        gate_after, _ = reconcile(
            self.fixture.workspace,
            contract,
            manifest,
            scope="workspace-full",
            root_id=None,
            source_ids=[],
            claim="workspace-synced",
            phase="after",
        )
        ev_dir = self.fixture.workspace / "tmp" / "bad-seed"
        ev_dir.mkdir(parents=True)

        def write_valid_ev() -> None:
            (ev_dir / "gate-after.json").write_text(json.dumps(gate_after), encoding="utf-8")
            (ev_dir / "verification.json").write_text(
                json.dumps({"source_immutability": True}), encoding="utf-8"
            )
            (ev_dir / "manifest-after.json").write_text(json.dumps(manifest), encoding="utf-8")
            (ev_dir / "source-after.json").write_text(json.dumps(state["files"]), encoding="utf-8")
            (ev_dir / "source-before.json").write_text(json.dumps(state["files"]), encoding="utf-8")

        # 1. Missing required file
        write_valid_ev()
        (ev_dir / "verification.json").unlink()
        res_missing = seed_baseline_from_evidence(self.fixture.workspace, contract, ev_dir)
        self.assertFalse(res_missing["seeded"])

        # 2. Failed source_immutability in verification.json
        write_valid_ev()
        (ev_dir / "verification.json").write_text(
            json.dumps({"source_immutability": False}), encoding="utf-8"
        )
        res_imm = seed_baseline_from_evidence(self.fixture.workspace, contract, ev_dir)
        self.assertFalse(res_imm["seeded"])

        # 3. Mismatched before and after snapshots in evidence_dir
        write_valid_ev()
        bad_before = {"Archive/a.md": {"sha256": "0" * 64, "size": 6}}
        (ev_dir / "source-before.json").write_text(json.dumps(bad_before), encoding="utf-8")
        res_mismatch_ba = seed_baseline_from_evidence(self.fixture.workspace, contract, ev_dir)
        self.assertFalse(res_mismatch_ba["seeded"])
        self.assertIn("before and after", res_mismatch_ba["reason"])

        # 4. Malformed/incomplete sha256 in source-after.json
        write_valid_ev()
        (ev_dir / "source-after.json").write_text(
            json.dumps({"Archive/a.md": {"sha256": "not-a-hex-hash", "size": 6}}),
            encoding="utf-8",
        )
        res_malformed = seed_baseline_from_evidence(self.fixture.workspace, contract, ev_dir)
        self.assertFalse(res_malformed["seeded"])
        self.assertIn("64-hex sha256", res_malformed["reason"])

        # 5. Partial-scope or incompatible gate-after.json
        write_valid_ev()
        bad_gate = dict(gate_after, eligible_count=99)
        (ev_dir / "gate-after.json").write_text(json.dumps(bad_gate), encoding="utf-8")
        res_bad_gate = seed_baseline_from_evidence(self.fixture.workspace, contract, ev_dir)
        self.assertFalse(res_bad_gate["seeded"])

        # 6. Genuine source content drift since snapshot
        write_valid_ev()
        self.fixture.source("Archive/a.md", "Alpha drifted\n")
        res_drift = seed_baseline_from_evidence(self.fixture.workspace, contract, ev_dir)
        self.assertFalse(res_drift["seeded"])
        self.assertEqual(res_drift["modified_files"], ["Archive/a.md"])
        self.assertFalse((self.fixture.workspace / BASELINE_RELATIVE_PATH).exists())


if __name__ == "__main__":
    unittest.main()
