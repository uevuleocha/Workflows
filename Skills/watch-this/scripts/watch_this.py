"""Prepare auditable still-frame selections and verify agent batch notes."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
import uuid
from datetime import datetime
from html import unescape
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import parse_qs, urlparse

import numpy as np
from PIL import Image


REPORT_HEADINGS = (
    "Agent Provenance",
    "Overview",
    "Procedure (Speaker's Method)",
    "Deep Summary (Chronological)",
    "Visual vs Spoken Discrepancies and Unreadable Detail",
    "Coverage and Limits",
    "Agent Change Log",
)
REPORT_INPUT_NAME = "report_input.md"
REPORT_START_MARKER = "<<<WATCH_THIS_REPORT_START>>>"
REPORT_END_MARKER = "<<<WATCH_THIS_REPORT_END>>>"
PROBE_MIN_CHARS = 20_000
PROVENANCE_FIELDS = ("Content owner", "Original writing agent", "Original writing LLM", "Created", "Artifact role")
PLACEHOLDER_SESSION_IDS = {"unavailable", "unknown", "none", "null", "n/a", "tbd", "pending"}


def table_cells(line: str) -> list[str]:
    if not line.startswith("|") or not line.endswith("|"):
        raise ValueError("incomplete Markdown table row")
    return [cell.strip() for cell in line[1:-1].split("|")]


def display_width(value: str) -> int:
    return sum(0 if unicodedata.combining(character) else 2 if unicodedata.east_asian_width(character) in {"F", "W"} else 1 for character in value)


def aligned_table(rows: list[list[str]]) -> list[str]:
    widths = [max(3, *(display_width(row[column]) for row in rows)) for column in range(len(rows[0]))]

    def formatted(row: list[str]) -> str:
        return "| " + " | ".join(cell + " " * (width - display_width(cell)) for cell, width in zip(row, widths)) + " |"

    return [formatted(rows[0]), "| " + " | ".join("-" * width for width in widths) + " |", *(formatted(row) for row in rows[1:])]


def validate_table_widths(lines: list[str]) -> None:
    for line in lines:
        if line.startswith("|") and line.endswith("|"):
            if display_width(line) > 175:  # aim for 160; up to 175 passes
                raise ValueError("Markdown table exceeds 175 columns")
            if any(display_width(cell) > 80 for cell in table_cells(line)):
                raise ValueError("Markdown table cell exceeds 80 columns")


def valid_session_id(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip()) and value.strip() == value and value.casefold() not in PLACEHOLDER_SESSION_IDS


def register(args: argparse.Namespace) -> None:
    stage = args.stage.resolve()
    if not (stage / "manifest.json").is_file():
        raise FileNotFoundError(f"stage manifest is missing: {stage}")
    if not re.fullmatch(r"batch_\d{3,}\.json", args.batch):
        raise ValueError("--batch must be a batch_000.json-style filename")
    ledger_path = stage / "session_ids.json"
    ledger = json.loads(ledger_path.read_text(encoding="utf-8")) if ledger_path.exists() else {"batches": {}}
    batches = ledger["batches"]
    entry = batches.get(args.batch)
    if args.resume:
        if entry is None:
            raise ValueError(f"{args.batch}: cannot resume an unregistered helper")
        session_id = entry["active_session_id"]
        if not valid_session_id(session_id):
            raise ValueError(f"{args.batch}: active session ID is invalid")
        if args.session_id and args.session_id != session_id:
            raise ValueError(f"{args.batch}: resume must keep the active session ID")
        entry["resumes"] += 1
        action = "resume"
    else:
        if bool(entry) != bool(args.retry):
            raise ValueError(f"{args.batch}: use --retry only for an existing assignment; use a fresh launch otherwise")
        session_id = args.session_id or f"launch-nonce:{uuid.uuid4()}"
        if not valid_session_id(session_id):
            raise ValueError("session ID is empty or a placeholder")
        if any(attempt["session_id"] == session_id for item in batches.values() for attempt in item["attempts"]):
            raise ValueError(f"duplicate launch session ID: {session_id}")
        if entry is None:
            entry = {"active_session_id": session_id, "attempts": [], "resumes": 0}
            batches[args.batch] = entry
            action = "launch"
        else:
            entry["attempts"][-1]["status"] = "superseded"
            entry["active_session_id"] = session_id
            action = "retry"
        entry["attempts"].append({"session_id": session_id, "status": "active"})
    ledger_path.write_text(json.dumps(ledger, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"ledger": str(ledger_path), "batch": args.batch, "session_id": session_id, "action": action}))


def decode_report_entities(text: str) -> str:
    entities = {"&amp;": "&", "&lt;": "<", "&gt;": ">", "&quot;": '"', "&#39;": "'"}
    return re.sub(r"&(?:amp|lt|gt|quot|#39);", lambda match: entities[match.group()], text)


def normalized_report(raw: str, manifest: dict, agent: str, model: str, save_context: str) -> str:
    lines = decode_report_entities(raw).splitlines()
    start = next((index for index, line in enumerate(lines) if line.startswith("# ")), None)
    if start is None:
        raise ValueError("report title is missing")
    lines = lines[start:]
    headings = [(index, line[3:]) for index, line in enumerate(lines) if line.startswith("## ")]
    required = list(REPORT_HEADINGS)
    found = [heading for _, heading in headings]
    for heading in required:
        if found.count(heading) != 1:
            raise ValueError(f"report requires one ## {heading} heading")
    positions = [found.index(heading) for heading in required]
    if positions != sorted(positions):
        raise ValueError("report headings are out of order")
    optional = found[positions[3] + 1 : positions[4]]
    if len(found) != len(required) + len(optional):
        raise ValueError("unexpected report heading outside requested-focus section")
    provenance_start = headings[positions[0]][0] + 1
    provenance_end = headings[positions[1]][0]
    provenance_rows = [table_cells(line) for line in lines[provenance_start:provenance_end] if line.startswith("|")]
    if len(provenance_rows) != 7 or provenance_rows[0] != ["Field", "Value"] or any(len(row) != 2 for row in provenance_rows) or [row[0] for row in provenance_rows[2:]] != list(PROVENANCE_FIELDS):
        raise ValueError("provenance must contain exactly the five ordered fields")
    if any(len(row) != 2 or not row[1] for row in provenance_rows[2:]):
        raise ValueError("provenance has a missing or malformed value")
    if not all(re.fullmatch(r":?-{3,}:?", cell) for cell in provenance_rows[1]):
        raise ValueError("provenance table separator is malformed")
    citations = set(re.findall(r"\bframe_[A-Za-z0-9_]+\.jpg\b", "\n".join(lines)))
    known_frames = {row["file"] for row in manifest["frames"]}
    if not citations:
        raise ValueError("report cites no selected frame")
    unknown = citations - known_frames
    if unknown:
        raise ValueError(f"report cites unknown frame: {sorted(unknown)[0]}")
    log_start = headings[positions[-1]][0]
    tail = lines[log_start + 1 :]
    table_start = next((index for index, line in enumerate(tail) if line.startswith("|")), None)
    if table_start is None or len(tail) < table_start + 3:
        raise ValueError("Agent Change Log is truncated")
    header = table_cells(tail[table_start])
    if header != ["Date and Time", "Agent", "Model", "Action", "Scope"]:
        raise ValueError("Agent Change Log header is malformed")
    separator = table_cells(tail[table_start + 1])
    if len(separator) != 5 or not all(re.fullmatch(r":?-{3,}:?", cell) for cell in separator):
        raise ValueError("Agent Change Log separator is malformed")
    last_row = table_start + 1
    for index in range(table_start + 2, len(tail)):
        if not tail[index].startswith("|"):
            break
        cells = table_cells(tail[index])
        if len(cells) != 5 or any(not cell for cell in cells):
            raise ValueError("Agent Change Log row is truncated")
        last_row = index
    if last_row == table_start + 1:
        raise ValueError("Agent Change Log has no complete row")
    if not agent.strip() or not model.strip():
        raise ValueError("saving agent and exact model are required")
    saved_by = "writer saved own text" if save_context == "writer" else "orchestrator saved writer text"
    now = datetime.now().strftime("%Y-%m-%d-%H:%M:%S")
    log_rows = [table_cells(tail[index]) for index in [table_start, *range(table_start + 2, last_row + 1)]]
    log_rows.append([now, agent.strip(), model.strip(), "Saved", saved_by])
    result_lines = lines[: log_start + 1] + tail[:table_start] + aligned_table(log_rows)
    validate_table_widths(result_lines)
    return "\n".join(result_lines) + "\n"


def save_report(args: argparse.Namespace) -> None:
    stage = args.stage.resolve()
    report_path = stage / "report.md"
    if args.probe and args.overwrite:
        raise ValueError("--probe cannot be combined with --overwrite")
    if report_path.exists() and not args.overwrite:
        raise FileExistsError(f"report already exists: {report_path}; pass --overwrite explicitly")
    raw = args.input.read_text(encoding="utf-8-sig") if args.input else sys.stdin.read().removeprefix("\ufeff")
    if args.save_context == "orchestrator":
        lines = raw.splitlines(keepends=True)
        marker_lines = [decode_report_entities(line.rstrip("\r\n")) for line in lines]
        starts = [index for index, line in enumerate(marker_lines) if line == REPORT_START_MARKER]
        ends = [index for index, line in enumerate(marker_lines) if line == REPORT_END_MARKER]
        if len(starts) != 1 or len(ends) != 1 or starts[0] >= ends[0]:
            raise ValueError("orchestrator report requires one ordered start and end marker")
        raw = "".join(lines[starts[0] + 1 : ends[0]])
    if args.probe and len(raw) < PROBE_MIN_CHARS:
        raise ValueError(f"probe report must contain at least {PROBE_MIN_CHARS} characters")
    manifest = json.loads((stage / "manifest.json").read_text(encoding="utf-8"))
    report = normalized_report(raw, manifest, args.agent, args.model, args.save_context)
    with report_path.open("w" if args.overwrite else "x", encoding="utf-8", newline="\n") as output:
        output.write(report)
    if args.input and args.input.resolve() == stage / REPORT_INPUT_NAME:
        args.input.unlink()
    result = {"report": str(report_path), "characters": len(report), "sha256": digest(report_path)}
    if args.probe:
        report_path.unlink()
        result["probe_writable"] = True
    print(json.dumps(result, ensure_ascii=False))


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def command(arguments: list[str], *, capture: bool = False) -> str:
    result = subprocess.run(arguments, check=False, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if result.returncode:
        detail = (result.stderr or result.stdout).strip().splitlines()
        last_line = re.sub(r"https?://\S+", "<url>", detail[-1] if detail else "no detail")
        raise RuntimeError(f"{arguments[0]} failed ({result.returncode}): {last_line}")
    return result.stdout if capture else ""


def youtube_id(url: str) -> str:
    parsed = urlparse(url)
    host = (parsed.hostname or "").lower()
    if parsed.scheme != "https" or parsed.username or parsed.password:
        raise ValueError("use one public HTTPS YouTube URL")
    if host == "youtu.be":
        video_id = parsed.path.strip("/")
    elif host in {"youtube.com", "www.youtube.com", "m.youtube.com"} and parsed.path == "/watch":
        video_id = parse_qs(parsed.query).get("v", [""])[0]
    else:
        raise ValueError("use a youtu.be or youtube.com/watch URL")
    if not re.fullmatch(r"[A-Za-z0-9_-]{11}", video_id):
        raise ValueError("YouTube video ID is invalid")
    return video_id


def safe_name(value: str) -> str:
    cleaned = re.sub(r'[<>:"/\\|?*\x00-\x1f]', " ", value).strip(" .")
    cleaned = re.sub(r"\s+", " ", cleaned)
    if not cleaned or cleaned in {".", ".."}:
        raise ValueError("title or Subject is empty after path sanitization")
    return cleaned[:100]


def stamp(seconds: float) -> str:
    minutes, remainder = divmod(seconds, 60)
    return f"{int(minutes):02d}:{remainder:04.1f}"


def parse_vtt(path: Path, source_url: str, caption_kind: str) -> list[tuple[float, str]]:
    entries: list[tuple[float, str]] = []
    previous_words: list[str] = []
    for block in re.split(r"\n\s*\n", path.read_text(encoding="utf-8-sig")):
        match = re.search(r"(\d\d):(\d\d):(\d\d)\.(\d+)\s+-->", block)
        if not match:
            continue
        seconds = int(match[1]) * 3600 + int(match[2]) * 60 + int(match[3]) + int(match[4][:3].ljust(3, "0")) / 1000
        lines = block.splitlines()
        cue_index = next(index for index, line in enumerate(lines) if "-->" in line)
        value = unescape(re.sub(r"<[^>]+>", "", " ".join(lines[cue_index + 1 :])))
        words = re.sub(r"\s+", " ", value).strip().split()
        overlap = 0
        for length in range(min(len(previous_words), len(words)), 0, -1):
            if previous_words[-length:] == words[:length]:
                overlap = length
                break
        if words[overlap:]:
            entries.append((seconds, " ".join(words[overlap:])))
        previous_words = words
    return entries


def fetch_captions(executable: str, version: str, url: str, stage: Path, runner=command) -> str | None:
    failures = []
    for language in ("en-orig", "en"):
        try:
            runner([executable, "--no-playlist", "--skip-download", "--write-subs", "--write-auto-subs", "--sub-langs", language, "--sub-format", "vtt", "-o", str(stage / "source.%(ext)s"), url])
        except RuntimeError as error:
            status = re.search(r"HTTP Error (\d{3})", str(error))
            failures.append(f"{language}: HTTP {status[1]}" if status else f"{language}: download failed")
        if (stage / f"source.{language}.vtt").is_file():
            return "; ".join(failures) or None
    return f"yt-dlp {version} original English captions unavailable" + (f" ({'; '.join(failures)})" if failures else "")


def version_parts(value: str) -> tuple[int, ...]:
    if not re.fullmatch(r"\d{4}\.\d{1,2}\.\d{1,2}(?:\.\d+)?", value):
        raise ValueError("unrecognized yt-dlp version")
    return tuple(int(part) for part in value.split("."))


def latest_version() -> str:
    request = Request("https://api.github.com/repos/yt-dlp/yt-dlp/releases/latest", headers={"Accept": "application/vnd.github+json", "User-Agent": "watch-this"})
    with urlopen(request, timeout=8) as response:
        value = json.load(response)["tag_name"]
    version_parts(value)
    return value


def installer_for(executable: str, version: str) -> tuple[str, list[str]] | None:
    path = Path(executable).resolve()
    normalized = str(path).replace("\\", "/").lower()
    if re.search(r"/microsoft/winget/packages/yt-dlp\.yt-dlp_[^/]+/yt-dlp\.exe$", normalized):
        return "winget", ["winget", "upgrade", "--id", "yt-dlp.yt-dlp", "--exact", "--source", "winget"]
    pip_paths = {Path(sys.executable).resolve().parent / "Scripts" / "yt-dlp.exe", Path(sys.executable).resolve().parent / "yt-dlp.exe", Path(sys.executable).resolve().parent / "yt-dlp"}
    if path in pip_paths:
        try:
            from importlib.metadata import version as package_version
            if package_version("yt-dlp") == version:
                return "pip", [sys.executable, "-m", "pip", "install", "--upgrade", "yt-dlp"]
        except Exception:
            pass
    if path.name.lower() == "yt-dlp.exe" and path.is_file():
        with path.open("rb") as executable_file:
            executable_file.seek(max(0, path.stat().st_size - 4096))
            if b"MEI\x0c\x0b\x0a\x0b\x0e" in executable_file.read():
                return "standalone", [str(path), "-U"]
    return None


def executable_after_update(executable: str, installer: str, target_version: str) -> str:
    if installer != "winget":
        return executable
    package_root = Path(executable).resolve().parent.parent
    candidates = [executable, shutil.which("yt-dlp"), *(str(path) for path in package_root.glob("yt-dlp.yt-dlp_*/yt-dlp.exe"))]
    for candidate in dict.fromkeys(item for item in candidates if item):
        try:
            if command([candidate, "--version"], capture=True).strip() == target_version:
                return candidate
        except (OSError, RuntimeError):
            continue
    raise RuntimeError("WinGet changed the executable path; reopen the terminal and identify the installed yt-dlp executable")


class UpdateOffer(Exception):
    def __init__(self, version: str, installer: str, update_command: list[str], failure: str):
        self.version = version
        self.installer = installer
        self.update_command = update_command
        self.failure = failure


def download(url: str, stage: Path, approved_version: str | None = None) -> tuple[str, str, str, float, str | None]:
    executable = shutil.which("yt-dlp")
    if not executable:
        raise RuntimeError("yt-dlp not found; update/install it through your package manager, then retry")
    version = command([executable, "--version"], capture=True).strip()
    installer = installer_for(executable, version)
    update_attempted = False
    while True:
        try:
            metadata = json.loads(command([executable, "--dump-single-json", "--skip-download", "--no-playlist", url], capture=True))
            command([executable, "--no-playlist", "-f", "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/b", "--merge-output-format", "mp4", "-o", str(stage / "source.%(ext)s"), url])
            break
        except RuntimeError as error:
            failure = f"yt-dlp {version}: {error}"
            if update_attempted:
                raise RuntimeError(f"video retry failed: {failure}; manual command: {subprocess.list2cmdline(installer[1])}") from error
            try:
                available = latest_version()
            except (OSError, ValueError, KeyError, json.JSONDecodeError):
                available = None
            if not installer:
                raise RuntimeError(f"{failure}; installer unknown. Identify the executable with your shell's command lookup, then check its package manager before updating") from error
            update_command = installer[1]
            manual = subprocess.list2cmdline(update_command)
            try:
                newer = bool(available) and version_parts(available) > version_parts(version)
            except ValueError:
                raise RuntimeError(f"{failure}; installed version {version!r} is not a dated yt-dlp release, so a newer release cannot be verified. Manual command if you choose to update: {manual}") from error
            if not newer:
                raise RuntimeError(f"{failure}; no newer release verified. Manual command if you choose to update: {manual}") from error
            if approved_version != available:
                if approved_version:
                    raise RuntimeError(f"{failure}; approval was for {approved_version}, but available version is {available}. Ask again before updating") from error
                raise UpdateOffer(available, installer[0], update_command, failure) from error
            try:
                command(update_command)
                executable = executable_after_update(executable, installer[0], available)
                updated_version = command([executable, "--version"], capture=True).strip()
                if version_parts(updated_version) < version_parts(available):
                    raise RuntimeError(f"yt-dlp still reports {updated_version}")
                version = updated_version
            except (OSError, RuntimeError, ValueError) as update_error:
                raise RuntimeError(f"update failed: {update_error}; manual command: {manual}") from update_error
            update_attempted = True
    source = stage / "source.mp4"
    if not source.is_file():
        raise RuntimeError(f"yt-dlp {version} produced no source.mp4")
    duration = float(json.loads(command(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(source)], capture=True))["format"]["duration"])
    caption_issue = fetch_captions(executable, version, url, stage)
    return str(metadata.get("title") or "Untitled"), str(metadata.get("id") or ""), version, duration, caption_issue


def write_transcript(stage: Path, url: str, caption_issue: str | None = None) -> tuple[int, str, str | None]:
    chosen = [path for path in (stage / "source.en-orig.vtt", stage / "source.en.vtt") if path.is_file()][:1]
    if not chosen:
        reason = caption_issue or "Original English captions unavailable"
        content = f"# Transcript\n\nSource: {url}\n\nCaptions unavailable: {reason}. This is not an audio transcription.\n"
        (stage / "transcript.md").write_text(content, encoding="utf-8")
        return 0, "unavailable", reason
    caption_kind = "YouTube English captions (manual/automatic kind unverified)"
    entries = parse_vtt(chosen[0], url, caption_kind)
    if not entries:
        reason = "Original English caption file contained no usable cues"
        (stage / "transcript.md").write_text(f"# Transcript\n\nSource: {url}\n\nCaptions unavailable: {reason}. This is not an audio transcription.\n", encoding="utf-8")
        return 0, "unavailable", reason
    lines = ["# Transcript", "", f"Source: {url}", f"Caption kind: {caption_kind}; file: {chosen[0].name}", "Timestamps are source cue starts; overlapping rolling captions are collapsed.", ""]
    if caption_issue:
        lines.append(f"Caption retrieval note: {caption_issue}")
        lines.append("")
    lines.extend(f"[{stamp(seconds)}] {words}" for seconds, words in entries)
    (stage / "transcript.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return len(entries), caption_kind, caption_issue


# Six named levels, most frames first. "very-low" is the default and "high" reproduces the original selection; every level still keeps first, final and backup frames.
SENSITIVITY = {
    "very-high": {"threshold": 0.004, "change_gap": 1.0, "backup_gap": 8.0},
    "high": {"threshold": 0.008, "change_gap": 2.0, "backup_gap": 12.0},
    "medium": {"threshold": 0.03, "change_gap": 4.0, "backup_gap": 20.0},
    "low": {"threshold": 0.06, "change_gap": 6.0, "backup_gap": 30.0},
    "very-low": {"threshold": 0.12, "change_gap": 10.0, "backup_gap": 45.0},
    "minimal": {"threshold": 0.2, "change_gap": 15.0, "backup_gap": 60.0},
}


def sensitivity_level(value: str) -> str:
    level = re.sub(r"[\s_]+", "-", value.strip().lower())
    if level not in SENSITIVITY:
        raise argparse.ArgumentTypeError(f"choose one of: {', '.join(SENSITIVITY)}")
    return level


def sampling_settings(args: argparse.Namespace) -> tuple[str, dict]:
    settings = dict(SENSITIVITY[args.sensitivity])
    overrides = {key: getattr(args, key) for key in settings if getattr(args, key) is not None}
    settings.update(overrides)
    if not 0 <= settings["threshold"] <= 1 or args.gray_delta < 1 or settings["change_gap"] <= 0 or settings["backup_gap"] <= 0:
        raise ValueError("sampling settings must be positive; threshold must be 0..1")
    return (f"{args.sensitivity} + custom" if overrides else args.sensitivity), settings


class Selector:
    def __init__(self, threshold: float, change_gap: float, backup_gap: float, gray_delta: int):
        self.threshold, self.change_gap, self.backup_gap, self.gray_delta = threshold, change_gap, backup_gap, gray_delta
        self.last_gray = None
        self.last_kept = -1.0
        self.last_change = -1.0

    def step(self, index: int, seconds: float, gray, final: bool) -> tuple[str, float] | None:
        difference = 0.0 if self.last_gray is None else float(np.mean(np.abs(gray - self.last_gray) >= self.gray_delta))
        first = index == 0
        backup = not first and seconds - self.last_kept >= self.backup_gap
        change = not first and difference >= self.threshold and seconds - self.last_change >= self.change_gap
        if not (first or final or backup or change):
            return None
        self.last_gray = gray
        self.last_kept = seconds
        if change:
            self.last_change = seconds
        return ("first" if first else "final" if final else "change" if change else "backup"), difference


def sample(stage: Path, settings: dict, gray_delta: int, candidates: Path | None = None) -> dict:
    if candidates is None:
        candidates = stage / "candidates"
        candidates.mkdir()
        command(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(stage / "source.mp4"), "-vf", "fps=2,scale=1280:720:force_original_aspect_ratio=decrease:force_divisible_by=2", "-q:v", "3", str(candidates / "%06d.jpg")])
    frames = stage / "frames"
    frames.mkdir()
    paths = sorted(candidates.glob("*.jpg"))
    if not paths:
        raise RuntimeError("ffmpeg decoded no candidate frames")
    selected = []
    chosen = Selector(gray_delta=gray_delta, **settings)
    previews = {level: Selector(gray_delta=gray_delta, **preset) for level, preset in SENSITIVITY.items()}
    preview_counts = dict.fromkeys(SENSITIVITY, 0)
    for index, path in enumerate(paths):
        seconds = index / 2
        final = index == len(paths) - 1
        with Image.open(path) as image:
            gray = np.asarray(image.convert("L").resize((640, 360)), dtype=np.int16)
            width, height = image.size
        for level, selector in previews.items():
            preview_counts[level] += selector.step(index, seconds, gray, final) is not None
        kept = chosen.step(index, seconds, gray, final)
        if kept:
            reason, difference = kept
            name = f"frame_{index:06d}_{int(seconds * 1000):09d}ms.jpg"
            target = frames / name
            shutil.copyfile(path, target)
            selected.append({"index": index, "seconds": seconds, "timestamp": stamp(seconds), "file": name, "reason": reason, "difference": round(difference, 6), "width": width, "height": height, "bytes": target.stat().st_size, "sha256": digest(target)})
    preview = {level: {"selected": count, "batches_at_15": math.ceil(count / 15)} for level, count in preview_counts.items()}
    return {"candidate_fps": 2, "candidate_count": len(paths), "candidates_dir": str(candidates), "threshold_fraction": settings["threshold"], "gray_delta": gray_delta, "min_change_interval_seconds": settings["change_gap"], "backup_interval_seconds": settings["backup_gap"], "sensitivity_preview": preview, "uncapped_selected_count": len(selected), "frames": selected}


def check_in(stage: Path, manifest: dict) -> None:
    count = len(manifest["frames"])
    print(json.dumps({"stage": str(stage), "title": manifest["title"], "duration_seconds": manifest["duration_seconds"], "sensitivity": manifest["sensitivity"], "candidate_count": manifest["candidate_count"], "selected_count": count, "batches_at_15": math.ceil(count / 15), "selected_frame_bytes": sum(row["bytes"] for row in manifest["frames"]), "sensitivity_preview": manifest["sensitivity_preview"], "caption_cues": manifest["caption_cues"], "caption_reason": manifest["caption_reason"], "actual_model_usage": "unknown; no images read by an agent", "next": "check in: keep this level / reselect another level / cancel"}, ensure_ascii=False))


def prepare(args: argparse.Namespace) -> None:
    level, settings = sampling_settings(args)
    url = f"https://www.youtube.com/watch?v={youtube_id(args.url)}" if args.url else None
    workspace = args.workspace.resolve()
    if not (workspace / "CLAUDE.md").is_file() and not (workspace / "AGENTS.md").is_file():
        raise ValueError("workspace has no root contract file")
    subject = safe_name(args.subject)
    stage_root = workspace / "tmp" / "watch-this"
    stage_root.mkdir(parents=True, exist_ok=True)
    stage = stage_root / f"{datetime.now().strftime('%Y-%m-%d-%H%M%S')}-{youtube_id(url) if url else 'fixture'}"
    if stage.exists():
        raise FileExistsError(f"stage already exists: {stage}")
    stage.mkdir()
    if args.video:
        shutil.copyfile(args.video, stage / "source.mp4")
        if args.captions:
            shutil.copyfile(args.captions, stage / "source.en.vtt")
        title = args.title or args.video.stem
        video_id = "fixture"
        yt_dlp_version = "fixture; no download"
        caption_issue = None
        duration = float(json.loads(command(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(stage / "source.mp4")], capture=True))["format"]["duration"])
        url = args.url or "local fixture"
    else:
        title, video_id, yt_dlp_version, duration, caption_issue = download(url, stage, args.approve_update)
    if args.title and safe_name(args.title) != safe_name(title):
        print(f"Title differs: supplied={args.title!r}; source={title!r}")
    cue_count, caption_kind, caption_reason = write_transcript(stage, url, caption_issue)
    manifest = sample(stage, settings, args.gray_delta)
    manifest.update({"sensitivity": level, "url": url, "video_id": video_id, "title": title, "duration_seconds": duration, "subject": subject, "yt_dlp_version": yt_dlp_version, "caption_kind": caption_kind, "caption_cues": cue_count, "caption_reason": caption_reason})
    (stage / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    check_in(stage, manifest)


def reselect(args: argparse.Namespace) -> None:
    source = args.stage.resolve()
    original = json.loads((source / "manifest.json").read_text(encoding="utf-8"))
    candidates = Path(original.get("candidates_dir") or source / "candidates")
    if not candidates.is_dir():
        raise FileNotFoundError(f"candidate frames are gone: {candidates}; run prepare again")
    level, settings = sampling_settings(args)
    stage = source.parent / f"{source.name}-{args.sensitivity}"
    if stage.exists():
        raise FileExistsError(f"stage already exists: {stage}")
    stage.mkdir()
    shutil.copyfile(source / "transcript.md", stage / "transcript.md")
    manifest = sample(stage, settings, args.gray_delta, candidates)
    manifest.update({key: original[key] for key in ("url", "video_id", "title", "duration_seconds", "subject", "yt_dlp_version", "caption_kind", "caption_cues", "caption_reason")})
    manifest.update({"sensitivity": level, "source_stage": str(source)})
    (stage / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    check_in(stage, manifest)


def verify(args: argparse.Namespace) -> None:
    stage = args.stage.resolve()
    manifest = json.loads((stage / "manifest.json").read_text(encoding="utf-8"))
    ledger_path = stage / "session_ids.json"
    ledger = json.loads(ledger_path.read_text(encoding="utf-8"))["batches"] if ledger_path.exists() else None
    if manifest["uncapped_selected_count"] != len(manifest["frames"]):
        raise ValueError("manifest selected count does not match frame rows")
    expected = {row["index"]: row for row in manifest["frames"]}
    if len(expected) != len(manifest["frames"]):
        raise ValueError("duplicate index in manifest")
    actual = {}
    session_ids = set()
    previous_index = -1
    loaded_batches = []
    for batch_file in (stage / "batches").glob("*.json"):
        batch = json.loads(batch_file.read_text(encoding="utf-8-sig"))
        if not batch.get("frames"):
            raise ValueError(f"{batch_file}: no frame notes")
        loaded_batches.append((batch["frames"][0]["index"], batch_file, batch))
    for _, batch_file, batch in sorted(loaded_batches, key=lambda item: item[0]):
        if not valid_session_id(batch.get("session_id")) or not str(batch.get("model", "")).strip():
            raise ValueError(f"{batch_file}: missing session_id or model")
        if batch["session_id"] in session_ids:
            raise ValueError(f"{batch_file}: duplicate session_id")
        if ledger is not None:
            entry = ledger.get(batch_file.name)
            if entry is None or entry["active_session_id"] != batch["session_id"]:
                raise ValueError(f"{batch_file}: session_id does not match the active launch")
            if not entry["attempts"] or entry["attempts"][-1] != {"session_id": batch["session_id"], "status": "active"}:
                raise ValueError(f"{batch_file}: launch ledger is malformed")
            if any(attempt["status"] != "superseded" for attempt in entry["attempts"][:-1]):
                raise ValueError(f"{batch_file}: prior launch was not superseded")
        session_ids.add(batch["session_id"])
        for note in batch.get("frames", []):
            index = note["index"]
            if index <= previous_index:
                raise ValueError(f"frame {index}: batches are not strictly chronological")
            previous_index = index
            if index in actual:
                raise ValueError(f"duplicate assigned frame index {index}")
            if index not in expected:
                raise ValueError(f"unexpected frame index {index}")
            row = expected[index]
            for field in ("file", "timestamp", "sha256"):
                if note.get(field) != row[field]:
                    raise ValueError(f"frame {index}: {field} mismatch")
            if digest(stage / "frames" / row["file"]) != row["sha256"]:
                raise ValueError(f"frame {index}: image hash mismatch")
            for field in ("observed", "change", "speaker_claim", "uncertainty", "open_evidence"):
                if not str(note.get(field, "")).strip():
                    raise ValueError(f"frame {index}: missing {field}")
            actual[index] = {"batch": batch_file.name, "file": row["file"], "timestamp": row["timestamp"], "sha256": row["sha256"]}
    missing = sorted(expected.keys() - actual.keys())
    if missing:
        raise ValueError(f"missing {len(missing)} assigned frames; first index {missing[0]}")
    if ledger is not None and set(ledger) != {path.name for _, path, _ in loaded_batches}:
        raise ValueError("launch ledger and saved batches differ")
    batch_hashes = {path.name: digest(path) for path in sorted((stage / "batches").glob("*.json"))}
    coverage = {"manifest_sha256": digest(stage / "manifest.json"), "batch_sha256": batch_hashes, "selected_count": len(expected), "verified_count": len(actual), "sessions": sorted(session_ids), "frames": [{"index": index, **actual[index]} for index in expected]}
    if ledger is not None:
        coverage["session_ids_sha256"] = digest(ledger_path)
    (stage / "coverage.json").write_text(json.dumps(coverage, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"coverage": str(stage / "coverage.json"), "verified_count": len(actual), "complete": True}))


def grid(args: argparse.Namespace) -> None:
    stage = args.stage.resolve()
    manifest = json.loads((stage / "manifest.json").read_text(encoding="utf-8"))
    output = stage / "grids"
    if output.exists():
        raise FileExistsError(f"grid output already exists: {output}")
    output.mkdir()
    sheets = []
    rows = manifest["frames"]
    for offset in range(0, len(rows), 4):
        group = rows[offset : offset + 4]
        sheet = Image.new("RGB", (1280, 720), "white")
        for slot, row in enumerate(group):
            path = stage / "frames" / row["file"]
            if digest(path) != row["sha256"]:
                raise ValueError(f"frame {row['index']}: image hash mismatch")
            with Image.open(path) as image:
                tile = image.convert("RGB")
                tile.thumbnail((640, 360))
                sheet.paste(tile, ((slot % 2) * 640, (slot // 2) * 360))
        filename = f"grid_{offset // 4:04d}.jpg"
        sheet.save(output / filename, quality=90)
        sheets.append({"file": filename, "frame_indices": [row["index"] for row in group]})
    (output / "grid_manifest.json").write_text(json.dumps({"source_manifest_sha256": digest(stage / "manifest.json"), "sheets": sheets}, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"grids": len(sheets), "frames": len(rows), "directory": str(output)}))


def self_test() -> None:
    from io import StringIO
    from unittest.mock import patch

    requested_languages = []

    def blocked_caption(command_arguments: list[str]) -> str:
        language = command_arguments[command_arguments.index("--sub-langs") + 1]
        requested_languages.append(language)
        raise RuntimeError("HTTP Error 429: Too Many Requests")

    reason = fetch_captions("yt-dlp", "test-version", "https://www.youtube.com/watch?v=jNQXAC9IVRw", Path("__unused_caption_stage__"), blocked_caption)
    assert requested_languages == ["en-orig", "en"]
    assert reason == "yt-dlp test-version original English captions unavailable (en-orig: HTTP 429; en: HTTP 429)"
    transcript_output = []
    with patch.object(Path, "is_file", return_value=False), patch.object(Path, "write_text", side_effect=lambda content, encoding: transcript_output.append(content)):
        cue_count, caption_kind, transcript_reason = write_transcript(Path("__unused_caption_stage__"), "https://www.youtube.com/watch?v=jNQXAC9IVRw", reason)
    assert cue_count == 0 and caption_kind == "unavailable" and transcript_reason == reason
    assert reason in transcript_output[0] and "not an audio transcription" in transcript_output[0]
    calls = []

    def fake_command(arguments: list[str], *, capture: bool = False) -> str:
        calls.append(arguments)
        if arguments[1:] == ["--version"]:
            return "2026.07.04" if not any(call[0] == "winget" for call in calls) else "2026.10.26"
        if "--dump-single-json" in arguments:
            if not any(call[0] == "winget" for call in calls):
                raise RuntimeError("HTTP Error 403")
            return '{"title":"fixture","id":"jNQXAC9IVRw"}'
        if arguments[0] == "ffprobe":
            return '{"format":{"duration":"1.0"}}'
        return ""

    with patch("__main__.command", side_effect=fake_command), patch("__main__.shutil.which", return_value="yt-dlp.exe"), patch("__main__.installer_for", return_value=("winget", ["winget", "upgrade", "--id", "yt-dlp.yt-dlp", "--exact", "--source", "winget"])), patch("__main__.latest_version", return_value="2026.10.26"):
        try:
            download("https://www.youtube.com/watch?v=jNQXAC9IVRw", Path("__unused_update_stage__"))
            raise AssertionError("newer release did not require approval")
        except UpdateOffer as offer:
            assert offer.version == "2026.10.26" and offer.installer == "winget"
        assert not any(call[0] == "winget" for call in calls)
        try:
            download("https://www.youtube.com/watch?v=jNQXAC9IVRw", Path("__unused_update_stage__"), "2026.10.25")
            raise AssertionError("declined or mismatched approval updated yt-dlp")
        except RuntimeError as error:
            assert "Ask again" in str(error)
        assert not any(call[0] == "winget" for call in calls)
        with patch("__main__.installer_for", return_value=None):
            try:
                download("https://www.youtube.com/watch?v=jNQXAC9IVRw", Path("__unused_update_stage__"))
                raise AssertionError("unknown installer offered an update")
            except RuntimeError as error:
                assert "installer unknown" in str(error)
        assert not any(call[0] == "winget" for call in calls)
        with patch("__main__.executable_after_update", return_value="yt-dlp.exe"), patch("__main__.fetch_captions", return_value=None), patch.object(Path, "is_file", return_value=True):
            title, video_id, updated_version, duration, caption_issue = download("https://www.youtube.com/watch?v=jNQXAC9IVRw", Path("__unused_update_stage__"), "2026.10.26")
        assert (title, video_id, updated_version, duration, caption_issue) == ("fixture", "jNQXAC9IVRw", "2026.10.26", 1.0, None)
        assert sum(call[0] == "winget" for call in calls) == 1
    calls.clear()

    def undated_command(arguments: list[str], *, capture: bool = False) -> str:
        calls.append(arguments)
        if arguments[1:] == ["--version"]:
            return "nightly-build"
        raise RuntimeError("HTTP Error 403")

    with patch("__main__.command", side_effect=undated_command), patch("__main__.shutil.which", return_value="yt-dlp.exe"), patch("__main__.installer_for", return_value=("winget", ["winget", "upgrade", "--id", "yt-dlp.yt-dlp", "--exact", "--source", "winget"])), patch("__main__.latest_version", return_value="2026.10.26"):
        try:
            download("https://www.youtube.com/watch?v=jNQXAC9IVRw", Path("__unused_update_stage__"))
            raise AssertionError("undated version offered an update")
        except RuntimeError as error:
            assert "not a dated yt-dlp release" in str(error)
    assert not any(call[0] == "winget" for call in calls)

    def relinked_command(arguments: list[str], *, capture: bool = False) -> str:
        if arguments[0] == "__new_package__/yt-dlp.exe":
            return "2026.10.26\n"
        raise FileNotFoundError(arguments[0])

    with patch("__main__.command", side_effect=relinked_command), patch("__main__.shutil.which", return_value="__new_package__/yt-dlp.exe"):
        assert executable_after_update("__winget_links__/yt-dlp.exe", "winget", "2026.10.26") == "__new_package__/yt-dlp.exe"
    assert sensitivity_level("Very Low") == "very-low" and sensitivity_level("very_high") == "very-high"
    flat = np.zeros((360, 640), dtype=np.int16)
    small = flat.copy()
    small[:, :26] = 200  # about 4% of pixels change
    large = flat.copy()
    large[:, :128] = 200  # 20% of pixels change
    grays = [flat] * 20 + [small] * 20 + [large] * 80
    kept = {}
    for level, preset in SENSITIVITY.items():
        selector = Selector(gray_delta=24, **preset)
        kept[level] = [index for index, gray in enumerate(grays) if selector.step(index, index / 2, gray, index == len(grays) - 1)]
    assert kept["high"] == [0, 20, 40, 64, 88, 112, 119]
    assert kept["very-low"] == [0, 40, 119]
    assert sensitivity_level("Minimal") == "minimal" and len(kept["minimal"]) <= len(kept["very-low"])
    counts = [len(kept[level]) for level in SENSITIVITY]
    assert counts == sorted(counts, reverse=True)
    temporary_root = next((root / "tmp" for root in (Path.cwd(), *Path.cwd().parents) if (root / "CLAUDE.md").is_file() and (root / "tmp").is_dir()), None)
    with tempfile.TemporaryDirectory(prefix="watch-this-self-test-", dir=temporary_root) as temporary:
        stage = Path(temporary)
        (stage / "frames").mkdir()
        (stage / "batches").mkdir()
        frame_file = stage / "frames" / "frame_000000_000000000ms.jpg"
        Image.new("RGB", (2, 2), "white").save(frame_file)
        frame_row = {"index": 0, "file": frame_file.name, "timestamp": "00:00.0", "sha256": digest(frame_file)}
        manifest = {"frames": [frame_row], "uncapped_selected_count": 1}
        (stage / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        note = {**frame_row, "observed": "white frame", "change": "batch first", "speaker_claim": "none", "uncertainty": "none", "open_evidence": "image-open fixture"}
        batch_path = stage / "batches" / "batch_000.json"

        def write_batch(session_id: str, frames: list[dict] | None = None) -> None:
            batch_path.write_text(json.dumps({"session_id": session_id, "model": "fixture-model", "frames": frames if frames is not None else [note]}), encoding="utf-8")

        def fails(action, expected_message: str) -> None:
            try:
                action()
                raise AssertionError(f"expected failure: {expected_message}")
            except (ValueError, FileExistsError) as error:
                assert expected_message in str(error), str(error)

        provenance = "\n".join((
            "| Field | Value |",
            "| --- | --- |",
            "| Content owner | Uzzy |",
            "| Original writing agent | Writer Agent |",
            "| Original writing LLM | writer-model |",
            "| Created | 2026-11-13 |",
            "| Artifact role | watch-this report |",
        ))
        report = "\n\n".join((
            "# Fixture Report",
            f"## Agent Provenance\n\n{provenance}",
            "## Overview\n\nEntity checks: &amp;lt; &lt; &gt; &quot; &#39;.",
            "## Procedure (Speaker&#39;s Method)\n\nStep one.",
            f"## Deep Summary (Chronological)\n\nSeen (`{frame_file.name}`).",
            "## Visual vs Spoken Discrepancies and Unreadable Detail\n\nNone.",
            "## Coverage and Limits\n\nOne selected frame.",
            "## Agent Change Log\n\n| Date and Time | Agent | Model | Action | Scope |\n| --- | --- | --- | --- | --- |\n| 2026-11-13-10:00:00 | Writer Agent | writer-model | Created | draft report |",
        ))
        report_input = stage / REPORT_INPUT_NAME
        save_args = argparse.Namespace(stage=stage, agent="Orchestrator Agent", model="exact-orchestrator-model", save_context="writer", input=report_input, overwrite=False, probe=True)
        probe_report = report.replace("Step one.", "Step one. " + "detail " * 3000)
        assert 200 <= len(report) < 2000
        assert len(probe_report) >= PROBE_MIN_CHARS
        report_input.write_text(report, encoding="utf-8")
        fails(lambda: save_report(save_args), "probe report must contain at least")
        assert report_input.exists() and not (stage / "report.md").exists()
        report_input.write_text(probe_report, encoding="utf-8")
        save_report(save_args)
        assert not report_input.exists() and not (stage / "report.md").exists()
        report_input.write_text("Chatter before report\n" + REPORT_START_MARKER + "\n" + report + "\n" + REPORT_END_MARKER + "\nTrailing chatter\n", encoding="utf-8")
        save_args.probe = False
        save_args.save_context = "orchestrator"
        save_report(save_args)
        saved_report = (stage / "report.md").read_text(encoding="utf-8")
        assert saved_report.startswith("# Fixture Report\n") and "orchestrator saved writer text" in saved_report
        assert not report_input.exists()
        assert "&lt; < > \" '." in saved_report and "Trailing chatter" not in saved_report
        assert REPORT_START_MARKER not in saved_report and REPORT_END_MARKER not in saved_report
        assert [cell for cell in table_cells(saved_report.splitlines()[-1])][1:4] == ["Orchestrator Agent", "exact-orchestrator-model", "Saved"]
        log_lines = saved_report.split("## Agent Change Log\n", 1)[1].splitlines()
        assert len({display_width(line) for line in log_lines if line.startswith("|")}) == 1
        assert all(display_width(line) <= 175 for line in log_lines if line.startswith("|"))
        fails(lambda: save_report(save_args), "report already exists")
        save_args.overwrite = True
        report_input.write_text(report, encoding="utf-8")
        fails(lambda: save_report(save_args), "one ordered start and end marker")
        assert report_input.exists()

        def rejected_report(candidate: str, message: str) -> None:
            before = digest(stage / "report.md")
            report_input.write_text(REPORT_START_MARKER + "\n" + candidate + "\n" + REPORT_END_MARKER + "\n", encoding="utf-8")
            fails(lambda: save_report(save_args), message)
            assert digest(stage / "report.md") == before

        rejected_report(report.replace("## Overview", "## Missing Overview"), "Overview")
        rejected_report(report.replace("## Overview", "## SWAP").replace("## Procedure (Speaker&#39;s Method)", "## Overview").replace("## SWAP", "## Procedure (Speaker&#39;s Method)"), "out of order")
        rejected_report(report.replace(f"`{frame_file.name}`", "no frame citation"), "cites no selected frame")
        rejected_report(report.replace(frame_file.name, "frame_999999_999999999ms.jpg"), "unknown frame")
        rejected_report(report[:-10], "incomplete Markdown table row")
        rejected_report(report.replace("| Content owner | Uzzy |", "| Content owner |"), "provenance")
        rejected_report(REPORT_START_MARKER + "\n" + report, "one ordered start and end marker")

        escaped_start = "&lt;&lt;&lt;WATCH_THIS_REPORT_START&gt;&gt;&gt;"
        escaped_end = "&lt;&lt;&lt;WATCH_THIS_REPORT_END&gt;&gt;&gt;"
        for start_marker, end_marker in (
            (escaped_start, escaped_end),
            (REPORT_START_MARKER, escaped_end),
            (escaped_start, REPORT_END_MARKER),
        ):
            draft = "\n".join(("# Before report", start_marker, report, end_marker, "Trailing chatter"))
            report_input.write_text(draft, encoding="utf-8")
            save_report(save_args)
            saved_report = (stage / "report.md").read_text(encoding="utf-8")
            assert saved_report.startswith("# Fixture Report\n")
            assert not any(text in saved_report for text in (
                "# Before report", "Trailing chatter", REPORT_START_MARKER, REPORT_END_MARKER, escaped_start, escaped_end,
            ))
            assert "Entity checks: &lt; < > \" '." in saved_report
            assert not report_input.exists()

        report_path = stage / "report.md"
        before = report_path.read_bytes()
        duplicate_start_draft = "\n".join((REPORT_START_MARKER, escaped_start, report, REPORT_END_MARKER))
        report_input.write_text(duplicate_start_draft, encoding="utf-8")
        fails(lambda: save_report(save_args), "one ordered start and end marker")
        assert report_path.read_bytes() == before
        assert report_input.read_text(encoding="utf-8") == duplicate_start_draft
        report_input.write_text(report, encoding="utf-8")
        save_args.save_context = "writer"
        save_args.agent = "Writer Agent"
        save_args.model = "writer-model"
        save_report(save_args)
        assert not report_input.exists()
        assert table_cells((stage / "report.md").read_text(encoding="utf-8").splitlines()[-1])[1:] == ["Writer Agent", "writer-model", "Saved", "writer saved own text"]
        report_input.write_bytes(b"\xef\xbb\xbf" + report.encode("utf-8"))
        save_report(save_args)
        assert not report_input.exists()
        save_args.input = None
        with patch.object(sys, "stdin", StringIO("\ufeff" + report)):
            save_report(save_args)
        save_args.input = report_input
        overwide = report.replace("## Overview\n\n", "## Overview\n\n| A | B |\n| --- | --- |\n| value | " + "x" * 175 + " |\n\n")
        rejected_report(overwide, "Markdown table exceeds 175 columns")
        save_args.model = "m" * 110
        rejected_report(report, "Markdown table exceeds 175 columns")
        save_args.model = "writer-model"
        assert report_input.exists()

        register_args = argparse.Namespace(stage=stage, batch="batch_000.json", session_id=None, retry=False, resume=False)
        register(register_args)
        ledger_path = stage / "session_ids.json"
        first_id = json.loads(ledger_path.read_text(encoding="utf-8"))["batches"]["batch_000.json"]["active_session_id"]
        assert first_id.startswith("launch-nonce:")
        write_batch(first_id)
        verify(argparse.Namespace(stage=stage))
        register_args.resume = True
        register(register_args)
        resumed = json.loads(ledger_path.read_text(encoding="utf-8"))["batches"]["batch_000.json"]
        assert resumed["active_session_id"] == first_id and resumed["resumes"] == 1
        register_args.resume = False
        register_args.retry = True
        register_args.session_id = "host-context-retry"
        register(register_args)
        retried = json.loads(ledger_path.read_text(encoding="utf-8"))["batches"]["batch_000.json"]
        assert retried["attempts"][0]["status"] == "superseded" and retried["active_session_id"] == "host-context-retry"
        fails(lambda: verify(argparse.Namespace(stage=stage)), "active launch")
        write_batch("host-context-retry")
        verify(argparse.Namespace(stage=stage))
        write_batch("unavailable")
        fails(lambda: verify(argparse.Namespace(stage=stage)), "missing session_id")
        write_batch("host-context-retry")
        duplicate_path = stage / "batches" / "batch_001.json"
        duplicate_path.write_text(batch_path.read_text(encoding="utf-8"), encoding="utf-8")
        fails(lambda: verify(argparse.Namespace(stage=stage)), "duplicate session_id")
        duplicate_path.unlink()
        batch_path.unlink()
        fails(lambda: verify(argparse.Namespace(stage=stage)), "missing 1 assigned frames")
        write_batch("host-context-retry", [note, note])
        fails(lambda: verify(argparse.Namespace(stage=stage)), "strictly chronological")
        write_batch("host-context-retry", [{**note, "sha256": "0" * 64}])
        fails(lambda: verify(argparse.Namespace(stage=stage)), "sha256 mismatch")
        write_batch("host-context-retry", [{**note, "index": 99}])
        fails(lambda: verify(argparse.Namespace(stage=stage)), "unexpected frame index")
    print("caption, update, selection, report saving, launch ledger and coverage checks: PASS")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    prepare_parser = subparsers.add_parser("prepare")
    prepare_parser.add_argument("--workspace", type=Path, required=True)
    prepare_parser.add_argument("--url")
    prepare_parser.add_argument("--subject", required=True)
    prepare_parser.add_argument("--title")
    prepare_parser.add_argument("--approve-update", help="exact release version explicitly approved by the chat user after an update offer")
    reselect_parser = subparsers.add_parser("reselect", help="pick frames again at another sensitivity from an existing stage's candidates; no download")
    reselect_parser.add_argument("--stage", type=Path, required=True)
    for selection_parser in (prepare_parser, reselect_parser):
        selection_parser.add_argument("--sensitivity", type=sensitivity_level, default="very-low", help="very-high, high, medium, low, very-low (default) or minimal")
        selection_parser.add_argument("--threshold", type=float, help="advanced override of the level's changed-pixel fraction")
        selection_parser.add_argument("--gray-delta", type=int, default=24)
        selection_parser.add_argument("--change-gap", type=float, help="advanced override of the level's minimum seconds between change frames")
        selection_parser.add_argument("--backup-gap", type=float, help="advanced override of the level's backup interval in seconds")
    prepare_parser.add_argument("--video", type=Path, help=argparse.SUPPRESS)
    prepare_parser.add_argument("--captions", type=Path, help=argparse.SUPPRESS)
    verify_parser = subparsers.add_parser("verify")
    verify_parser.add_argument("--stage", type=Path, required=True)
    register_parser = subparsers.add_parser("register", help="record one fresh helper launch, retry, or same-context resume")
    register_parser.add_argument("--stage", type=Path, required=True)
    register_parser.add_argument("--batch", required=True, help="batch_000.json-style output filename")
    register_parser.add_argument("--session-id", help="host context ID; omit to generate a distinct per-launch nonce")
    register_action = register_parser.add_mutually_exclusive_group()
    register_action.add_argument("--retry", action="store_true", help="supersede a failed launch with a fresh context and ID")
    register_action.add_argument("--resume", action="store_true", help="continue the same context and retain its ID")
    report_parser = subparsers.add_parser("save-report", help="validate a report draft and save report.md")
    report_parser.add_argument("--stage", type=Path, required=True)
    report_parser.add_argument("--agent", required=True, help="agent/context performing this filesystem write")
    report_parser.add_argument("--model", required=True, help="exact model ID of the saving context")
    report_parser.add_argument("--save-context", choices=("writer", "orchestrator"), required=True)
    report_parser.add_argument("--input", type=Path, help="writer text file; default is UTF-8 stdin")
    report_parser.add_argument("--overwrite", action="store_true", help="explicitly replace an existing report.md")
    report_parser.add_argument("--probe", action="store_true", help="test a full-size draft and report.md write, then remove both on success")
    grid_parser = subparsers.add_parser("grid", help="optional 2x2 contact sheets after user opt-in")
    grid_parser.add_argument("--stage", type=Path, required=True)
    subparsers.add_parser("self-test", help="deterministic caption, update-consent and sensitivity checks; no network")
    args = parser.parse_args()
    if args.command == "prepare":
        if not args.url and not args.video:
            parser.error("prepare requires --url")
        if args.url:
            youtube_id(args.url)
        try:
            sampling_settings(args)
        except ValueError as error:
            parser.error(str(error))
        try:
            prepare(args)
        except UpdateOffer as offer:
            print(json.dumps({"status": "update_approval_required", "failure": offer.failure, "installer": offer.installer, "available_version": offer.version, "update_command": subprocess.list2cmdline(offer.update_command), "question": f"Update yt-dlp to {offer.version} and retry?", "on_yes": f"Rerun prepare with --approve-update {offer.version}", "on_no": "Stop; no update was run. The update command is optional and manual."}, ensure_ascii=False))
            raise SystemExit(2)
    elif args.command == "reselect":
        try:
            sampling_settings(args)
        except ValueError as error:
            parser.error(str(error))
        reselect(args)
    elif args.command == "verify":
        verify(args)
    elif args.command == "register":
        register(args)
    elif args.command == "save-report":
        save_report(args)
    elif args.command == "grid":
        grid(args)
    else:
        self_test()


if __name__ == "__main__":
    main()
