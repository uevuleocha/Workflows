"""Read only the model field from the calling Buzz agent's own runtime log.

Prints one JSON object and nothing else from the log. Exit 0 only when the
newest `buzz-acp starting:` line names an explicit model.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Iterable, Optional


START_MARKER = "buzz-acp starting:"
ANSI = re.compile(r"\x1b\[[0-9;]*m")
MODEL_FIELD = re.compile(r"\bmodel=(\([^)]*\)|\S+)")
RELAY_FIELD = re.compile(r"\brelay=(\S+)")
EFFORT_SUFFIX = re.compile(r"^(?P<model>[^\[\]]+)\[(?P<effort>[^\[\]]+)\]$")
PUBKEY = re.compile(r"^[0-9a-f]{64}$")


def default_logs_dir() -> Path:
    return Path(os.environ.get("APPDATA", "")) / "xyz.block.buzz.app" / "agents" / "logs"


def own_pubkey() -> Optional[str]:
    try:
        output = subprocess.run(["buzz", "--format", "compact", "users", "get"], capture_output=True, text=True, encoding="utf-8", timeout=60, check=True).stdout
        profiles = json.loads(output)
    except (OSError, subprocess.SubprocessError, ValueError):
        return None
    if isinstance(profiles, list) and len(profiles) == 1:
        return profiles[0].get("pubkey")
    return None


def newest_start_model(lines: Iterable[str], pubkey: str, relay: Optional[str]) -> Optional[str]:
    """Return the raw model field from the newest start line for this identity."""

    found = None
    for raw in lines:
        if START_MARKER not in raw:
            continue
        line = ANSI.sub("", raw)
        if f"pubkey={pubkey}" not in line:
            continue
        if relay:
            relay_match = RELAY_FIELD.search(line)
            if not relay_match or relay_match.group(1).rstrip("/") != relay.rstrip("/"):
                continue
        model_match = MODEL_FIELD.search(line)
        found = model_match.group(1) if model_match else ""
    return found


def interpret(raw: Optional[str]) -> dict:
    if raw is None:
        return {"status": "missing", "model": None, "effort": None}
    if not raw or raw.startswith("("):
        return {"status": "default", "model": None, "effort": None}
    match = EFFORT_SUFFIX.match(raw)
    if match:
        return {"status": "ok", "model": match.group("model"), "effort": match.group("effort")}
    return {"status": "ok", "model": raw, "effort": None}


def resolve(logs_dir: Path, pubkey: str, relay: Optional[str]) -> dict:
    raw = None
    logs = sorted(logs_dir.glob(f"{pubkey}__*.log"), key=lambda path: path.stat().st_mtime)
    for log in logs:
        with log.open(encoding="utf-8", errors="replace") as handle:
            candidate = newest_start_model(handle, pubkey, relay)
        if candidate is not None:
            raw = candidate
    return interpret(raw)


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Print only the model field from this Buzz agent's newest buzz-acp start line.")
    parser.add_argument("--pubkey", help="own 64-character hex pubkey; default asks `buzz users get`")
    parser.add_argument("--relay", default=os.environ.get("BUZZ_RELAY_URL"), help="match this relay; default BUZZ_RELAY_URL")
    parser.add_argument("--logs-dir", type=Path, default=default_logs_dir())
    args = parser.parse_args(argv)

    pubkey = (args.pubkey or own_pubkey() or "").lower()
    if not PUBKEY.match(pubkey):
        print(json.dumps({"status": "missing", "model": None, "effort": None, "reason": "own pubkey unavailable"}))
        return 1
    result = resolve(args.logs_dir, pubkey, args.relay)
    print(json.dumps(result))
    return 0 if result["status"] == "ok" else 1


if __name__ == "__main__":
    sys.exit(main())
