"""Synthetic tests for the read-only OpenBot roster checker and the shared roster helper."""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import sqlite3
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

import check_openbot_roster as roster
import roster_common

SECRET = "SYNTHETIC_DO_NOT_PRINT"


def agent(name: str, provider: str = "claude", model: str = "claude-opus-5-5", effort: str = "high", **extra: object) -> dict:
    record = {
        "id": f"agent-{name.lower()}", "name": name, "provider": provider, "model": model,
        "reasoningEffort": effort, "access": "full", "additionalFolders": ["C:\\Hub Root"],
        "backupModels": {}, "description": f"{SECRET} description", "apiKey": SECRET,
    }
    record.update(extra)
    return record


def make_db(path: Path, records: list[dict]) -> None:
    connection = sqlite3.connect(path)
    connection.execute("CREATE TABLE projection_agents (agent_id TEXT, thread_id TEXT, model TEXT, updated_at TEXT, sort_order INTEGER, agent_json TEXT, last_event_sequence INTEGER)")
    for index, record in enumerate(records):
        connection.execute("INSERT INTO projection_agents VALUES (?, ?, ?, ?, ?, ?, ?)", (record["id"], SECRET, record["model"], "now", index, json.dumps(record), 1))
    connection.commit()
    connection.close()


def make_doc(path: Path, rows: list[tuple[str, ...]], extra_columns: tuple[str, ...] = ()) -> None:
    header = ("Agent", "Pronouns", "Seat", "Provider", "MxEL", *extra_columns)
    lines = ["# Roster Fixture", "", "## Roster", "", "| " + " | ".join(header) + " |", "| " + " | ".join("---" for _ in header) + " |"]
    lines += ["| " + " | ".join(row) + " |" for row in rows]
    lines += ["", "## Model Notes", "", "| Agent | Note |", "| --- | --- |", "| Ghost | not a roster row |", ""]
    path.write_text("\n".join(lines), encoding="utf-8")


def run(db: Path, doc: Path) -> tuple[int, str]:
    output = io.StringIO()
    argv = ["check_openbot_roster.py", "check", "--db", str(db), "--doc", str(doc)]
    with patch.object(sys, "argv", argv), contextlib.redirect_stdout(output):
        code = roster.main()
    text = output.getvalue()
    assert SECRET not in text, text
    return code, text


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    # Shared helper.
    assert roster_common.safe_path("C:\\Users\\Admin\\Uzzys Universe") == "C:\\Users\\Admin\\Uzzys Universe"
    assert roster_common.safe_path("https://host/?token=x") == "[unsafe or absent]"
    assert roster_common.safe_token("gpt-6-luna") == "gpt-6-luna" and roster_common.safe_token("a b") == "[unsafe or absent]"
    table = roster_common.parse_table("| Agent | X |\n| --- | --- |\n| Kemi | `1` |\n", "Agent", "Agent")
    assert table == {"Kemi": {"Agent": "Kemi", "X": "1"}}
    assert roster.split_mxel("claude-opus-5-5 high") == ("claude-opus-5-5", "high")
    assert roster.split_mxel("gpt-6-luna") == ("gpt-6-luna", "default")

    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary)
        db, doc = root / "openbot.db", root / "roster.md"
        kemi_row = ("Kemi", "she/her", "Reviewer", "Claude", "claude-opus-5-5 medium")
        tunde_row = ("Tunde", "he/him", "CTO", "Codex", "gpt-6-luna low")
        records = [agent("Kemi", effort="medium"), agent("Tunde", "codex", "gpt-6-luna", "low")]
        make_db(db, records)
        make_doc(doc, [kemi_row, tunde_row])
        before = digest(db)

        # Clean: matches the doc; settings without doc columns are shown and counted unverified.
        code, text = run(db, doc)
        assert code == 0 and "0 differences, 6 unverified comparisons" in text, text
        assert "Kemi | Not in roster doc, not compared | access=full | additionalFolders=C:\\Hub Root | backupModels=none" in text, text
        assert "Ghost" not in text, text
        assert digest(db) == before, "database changed"

        # Model, effort, and provider drift each count once.
        make_db(root / "drift.db", [agent("Kemi", "codex", "claude-opus-5", "low"), records[1]])
        code, text = run(root / "drift.db", doc)
        assert code == 1 and "3 differences" in text, text
        for line in ("Kemi | Provider | app=codex | file=claude", "Kemi | Model | app=claude-opus-5 | file=claude-opus-5-5", "Kemi | Effort | app=low | file=medium"):
            assert line in text, (line, text)

        # Presence on one side only, both directions.
        make_db(root / "extra.db", [*records, agent("Probe")])
        code, text = run(root / "extra.db", doc)
        assert code == 1 and "Probe | Agent presence | app=yes | file=no" in text, text
        make_doc(root / "extra.md", [kemi_row, tunde_row, ("Osas", "he/him", "CCO", "Antigravity", "claude-sonnet-5-5 low")])
        code, text = run(db, root / "extra.md")
        assert code == 1 and "Osas | Agent presence | app=no | file=yes" in text, text

        # When the doc carries the optional columns, they are compared, and backups render safely.
        backups = {"automatic": False, "order": [{"provider": "codex", "model": "gpt-6-luna", "reasoningEffort": "low"}, {"provider": "claude", "model": "claude-opus-5-5"}]}
        make_db(root / "cols.db", [agent("Kemi", effort="medium", backupModels=backups), records[1]])
        columns = ("Access", "Folders", "Backup models")
        rendered = "auto=off; order=codex/gpt-6-luna low > claude/claude-opus-5-5"
        make_doc(root / "cols.md", [(*kemi_row, "full", "C:\\Hub Root", rendered), (*tunde_row, "full", "C:\\Hub Root", "none")], columns)
        code, text = run(root / "cols.db", root / "cols.md")
        assert code == 0 and "0 differences, 0 unverified" in text and "Not compared" not in text, text
        make_doc(root / "cols2.md", [(*kemi_row, "read", "C:\\Other", "none"), (*tunde_row, "full", "C:\\Hub Root", "none")], columns)
        code, text = run(root / "cols.db", root / "cols2.md")
        assert code == 1 and "3 differences" in text and "Kemi | access | app=full | file=read" in text, text

        # A second Agent-keyed table in the Roster section (the Settings table) merges with the first.
        two = root / "two.md"
        two.write_text(
            "## Roster\n\n| Agent | Pronouns | Seat | Provider | MxEL |\n| --- | --- | --- | --- | --- |\n"
            "| Kemi | she/her | Reviewer | Claude | claude-opus-5-5 medium |\n| Tunde | he/him | CTO | Codex | gpt-6-luna low |\n\n"
            "**Settings:** note.\n\n| Agent | Access | Folders | Backup models |\n| --- | --- | --- | --- |\n"
            f"| Kemi | full | C:\\Hub Root | {rendered} |\n| Tunde | full | C:\\Hub Root | none |\n\n## Model Notes\n",
            encoding="utf-8",
        )
        code, text = run(root / "cols.db", two)
        assert code == 0 and "0 differences, 0 unverified" in text, text
        # A settings row missing for one agent leaves only that agent's three settings unverified.
        two.write_text(two.read_text(encoding="utf-8").replace("| Tunde | full | C:\\Hub Root | none |\n", ""), encoding="utf-8")
        code, text = run(root / "cols.db", two)
        assert code == 0 and "0 differences, 3 unverified" in text and "Tunde | Not in roster doc, not compared" in text, text

        # A record whose name cannot be shown safely is counted as unverified, never skipped silently.
        make_db(root / "odd.db", [*records, agent("x y", effort="medium")])
        code, text = run(root / "odd.db", doc)
        assert "Unreadable agent name | records=1 | status=unverified" in text and "7 unverified" in text, text

        # Unsafe folder values are never echoed.
        make_db(root / "unsafe.db", [agent("Kemi", effort="medium", additionalFolders=[f"https://x/?token={SECRET}"]), records[1]])
        code, text = run(root / "unsafe.db", doc)
        assert code == 0 and "additionalFolders=[unsafe or absent]" in text, text

        # Challenger seats: the roster's provider names map to app IDs, and one `<agent>/<model>` slash is safe.
        assert roster.file_provider_id("Z.ai (GLM)") == "acp" and roster.file_provider_id("DeepSeek") == "deepseek"
        assert roster.file_provider_id("Claude") == "claude"
        assert roster.model_id("glm-acp-agent/glm-5.4") == "glm-5.4" and roster.model_id("gpt-6-luna") == "gpt-6-luna"
        for bad in ("a/b/c", "/glm-5.4", "glm-acp-agent/", "../glm-5.4", f"x/{SECRET} y", "a b/glm-5.4"):
            assert roster.model_id(bad) == "[unsafe or absent]", bad
        db5, doc5 = root / "challengers.db", root / "challengers.md"
        make_db(db5, [
            agent("Ngozi", provider="acp", model="glm-acp-agent/glm-5.4", effort="high"),
            agent("Stephen", provider="deepseek", model="deepseek-flash", effort="max",
                  backupModels={"automatic": True, "order": [{"provider": "acp", "model": "glm-acp-agent/glm-5.4"}]}),
        ])
        make_doc(doc5, [
            ("Ngozi", "she/her", "CPO", "Z.ai (GLM)", "glm-5.4 high"),
            ("Stephen", "he/him", "DeepSeek Engineer", "DeepSeek", "deepseek-flash max"),
        ])
        code, text = run(db5, doc5)
        assert code == 0 and "0 differences" in text, text
        make_db(db6 := root / "challengers-drift.db", [
            agent("Ngozi", provider="acp", model="glm-acp-agent/glm-5.3", effort="high"),
            agent("Stephen", provider="acp", model="deepseek-flash", effort="max"),
        ])
        code, text = run(db6, doc5)
        assert code == 1 and "Ngozi | Model | app=glm-5.3 | file=glm-5.4" in text, text
        assert "Stephen | Provider | app=acp | file=deepseek" in text and "2 differences" in text, text

        # Missing database or roster table fails safely with exit 2 and no detail.
        code, text = run(root / "missing.db", doc)
        assert code == 2 and text.strip() == "Check failed safely: FileNotFoundError", text
        (root / "empty.md").write_text("# Nothing\n\n## Roster\n\nNo table.\n\n## End\n", encoding="utf-8")
        code, text = run(db, root / "empty.md")
        assert code == 2 and text.strip() == "Check failed safely: ValueError", text
        assert digest(db) == before, "database changed"

    print("PASS: shared helper, clean, provider/model/effort drift, presence both ways, optional columns compared, Settings table merged, unreadable names counted, unsafe values hidden, challenger provider names and slash model IDs, safe failures, database unchanged, secret non-disclosure")


if __name__ == "__main__":
    main()
