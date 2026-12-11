"""Read one OpenBot channel message's UTC time, read-only, for a council Poll marker.

OpenBot's channel history gives message IDs and sequence numbers but no time. The app
keeps each channel message's `createdAt` in its database, so this prints that one field
plus the IDs needed to tie it to the council thread. It never prints message text.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sqlite3
import sys
from datetime import datetime
from pathlib import Path


OPENBOT_MESSAGE = re.compile(r"(?:[a-z][a-z-]*-)?[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}(?:-[a-z]+-\d+)?")
CHANNEL = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")
SAFE_NAME = re.compile(r"[A-Za-z0-9 ._-]{1,64}")


def default_db() -> Path:
    return Path(os.environ.get("APPDATA", "")) / "OpenBot" / "openbot.db"


def utc_or_none(value: object) -> str | None:
    if not isinstance(value, str) or not value.endswith("Z"):
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.utcoffset() is None or parsed.utcoffset().total_seconds() != 0:
        return None
    return value


def lookup(db: Path, message_id: str, channel_id: str) -> dict:
    if not OPENBOT_MESSAGE.fullmatch(message_id):
        return {"status": "invalid", "reason": "not an OpenBot message ID"}
    if not CHANNEL.fullmatch(channel_id):
        return {"status": "invalid", "reason": "not an OpenBot channel ID"}
    if not db.is_file():
        return {"status": "missing", "reason": "database not found"}
    connection = sqlite3.connect(db.resolve().as_uri() + "?mode=ro", uri=True)
    try:
        connection.execute("PRAGMA query_only = ON")
        row = connection.execute(
            "SELECT channel_id, sequence, message_json FROM projection_channel_messages WHERE message_id = ?",
            (message_id,),
        ).fetchone()
    finally:
        connection.close()
    if row is None:
        return {"status": "missing", "reason": "no channel message with that ID"}
    found_channel, sequence, raw = row
    if found_channel != channel_id:
        return {"status": "mismatch", "reason": "message is in another channel"}
    try:
        record = json.loads(raw)
    except (TypeError, ValueError):
        return {"status": "missing", "reason": "message record unreadable"}
    message = record.get("message") if isinstance(record, dict) else None
    created = utc_or_none(message.get("createdAt") if isinstance(message, dict) else None)
    if created is None:
        return {"status": "missing", "reason": "message has no UTC time"}
    author = record.get("author") if isinstance(record.get("author"), dict) else {}
    name = author.get("name") if isinstance(author.get("name"), str) else ""
    return {
        "status": "ok",
        "messageId": message_id,
        "channelId": found_channel,
        "sequence": sequence if isinstance(sequence, int) else None,
        "author": name if SAFE_NAME.fullmatch(name) else "unreadable",
        "createdAt": created,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--message-id", required=True)
    parser.add_argument("--channel", required=True, help="the council channel ID; a message from another channel is refused")
    parser.add_argument("--db", type=Path, default=None, help="defaults to %%APPDATA%%\\OpenBot\\openbot.db")
    args = parser.parse_args(argv)
    try:
        result = lookup(args.db or default_db(), args.message_id, args.channel)
    except sqlite3.Error as error:
        result = {"status": "missing", "reason": f"database read failed: {type(error).__name__}"}
    print(json.dumps(result))
    return 0 if result["status"] == "ok" else 1


if __name__ == "__main__":
    sys.exit(main())
