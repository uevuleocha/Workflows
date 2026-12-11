"""Shared safe-print and roster-document parsing for the Buzz and OpenBot roster checkers.

Every value printed by either checker passes through one of the `safe_*` functions,
so an app record, environment value, URL, or free text is never echoed as is.
"""

from __future__ import annotations

import re
from pathlib import Path

VALID_PRONOUNS = {"she/her", "he/him", "they/them"}


def safe_name(value: object) -> str:
    text = str(value or "")
    return text if re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,39}", text) else "[invalid name]"


def safe_token(value: object) -> str:
    text = str(value or "")
    return text if re.fullmatch(r"[A-Za-z0-9_.\[\]-]{1,80}", text) else "[unsafe or absent]"


def safe_int(value: object) -> str:
    text = str(value or "")
    return text if re.fullmatch(r"[0-9]{1,10}", text) else "absent"


def safe_description(value: object) -> str:
    """Display a public description only if it has a small, plain-text shape."""
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9 ,.'()/-]{1,200}|[A-Za-z0-9 ,.'()/-]+ --> [A-Za-z0-9 ,.'()/-]+", value):
        return "[unsafe or absent]"
    return value if not re.search(r"(?i)(api.?key|token|secret|password|https?://)", value) else "[unsafe or absent]"


def safe_pronouns(value: object) -> str:
    text = str(value or "")
    return text if text in VALID_PRONOUNS else "[invalid or absent]"


def safe_path(value: object) -> str:
    """Display a local folder path only if it is a plain Windows or POSIX path with no URL or query."""
    text = str(value or "")
    if re.fullmatch(r"[A-Za-z]:[\\/][A-Za-z0-9 _.()'\\/-]{0,200}|/[A-Za-z0-9 _.()'/-]{0,200}", text):
        return text
    return "[unsafe or absent]"


def diff_line(name: str, field: str, observed: str, expected: str, observed_label: str = "panel") -> None:
    """Print one discrepancy line; callers pass only values already made safe."""
    print(f"{name} | {field} | {observed_label}={observed} | file={expected}")


def section(text: str, start: str, end: str) -> str:
    before, marker, tail = text.partition(start)
    if not marker:
        raise ValueError("required documentation section missing")
    body, marker, after = tail.partition(end)
    if not marker:
        raise ValueError("documentation section end missing")
    return body


def parse_table(text: str, header_first_cell: str, key_column: str) -> dict[str, dict[str, str]]:
    """Parse the pipe table whose header starts with `header_first_cell`, keyed by `key_column`."""
    rows: dict[str, dict[str, str]] = {}
    header = None
    for line in text.splitlines():
        if not line.startswith("|"):
            continue
        cells = [cell.strip().strip("`") for cell in line.strip().strip("|").split("|")]
        if cells and cells[0] == header_first_cell:
            header = cells
        elif header and len(cells) == len(header) and not set(cells[0]) <= {"-", ":", " "}:
            row = dict(zip(header, cells))
            if row.get(key_column):
                rows[row[key_column]] = row
    return rows


def read_utf8(path: Path) -> str:
    return path.read_text(encoding="utf-8")
