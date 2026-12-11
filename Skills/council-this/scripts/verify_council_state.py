import importlib.util
import json
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch


SCRIPT = Path(__file__).with_name("council_state.py")
specification = importlib.util.spec_from_file_location("council_state", SCRIPT)
council = importlib.util.module_from_spec(specification)
specification.loader.exec_module(council)
WORKSPACE_TMP = Path(__file__).resolve().parents[3] / "tmp"
LOOKUP = Path(__file__).with_name("openbot_message_time.py")
OB_CHANNEL = "f8d9c9e8-0000-4ff6-8637-527dd757c860"
OB_MARKER = "channel-result-cadb3e25-0000-4ff6-8637-527dd757c860-revision-0"


def command(*arguments, expect=0):
    result = subprocess.run([sys.executable, "-X", "utf8", str(SCRIPT), *map(str, arguments)],
                            capture_output=True, text=True, encoding="utf-8")
    assert result.returncode == expect, (arguments, result.stdout, result.stderr)
    return result.stdout.strip()


def create(workspace, topic, mode):
    return Path(command("create", "--workspace", workspace, "--subject", "Skills", "--topic", topic,
                        "--mode", mode, "--objective", "Select the best option", "--channel", "channel-1",
                        "--thread", "thread-1", "--anchor", "event-1", "--chair", "Chair", "--owner", "Uzo",
                        "--agent", "Heavy Agent", "--model", "GPT 6 Sol"))


def create_openbot(workspace, topic):
    return Path(command("create", "--workspace", workspace, "--subject", "Skills", "--topic", topic,
                        "--mode", "Poll", "--objective", "Select the best option", "--channel", OB_CHANNEL,
                        "--thread", "d674e240-0000-4824-a808-afd081bac86b", "--anchor", "c605143a-0000-4767-bcea-ccaa40d6ca00",
                        "--chair", "Chair", "--owner", "Uzo", "--platform", "openbot",
                        "--agent", "Mickey OpenBot Agent", "--model", "claude-opus-5-5"))


def lookup_db(path, created_at):
    connection = sqlite3.connect(path)
    connection.execute("CREATE TABLE projection_channel_messages (channel_id TEXT, message_id TEXT, sequence INTEGER, message_json TEXT)")
    record = {"id": OB_MARKER, "channelId": OB_CHANNEL, "author": {"kind": "agent", "name": "Sade"}, "sequence": 7,
              "message": {"id": OB_MARKER, "text": "SECRET-TEXT-NEVER-PRINTED Vote filed", "createdAt": created_at}}
    connection.execute("INSERT INTO projection_channel_messages VALUES (?, ?, ?, ?)", (OB_CHANNEL, OB_MARKER, 7, json.dumps(record)))
    connection.commit()
    connection.close()


def run_lookup(*arguments):
    result = subprocess.run([sys.executable, "-X", "utf8", str(LOOKUP), *map(str, arguments)],
                            capture_output=True, text=True, encoding="utf-8")
    return result.returncode, result.stdout


def seat(path, agent):
    command("add-seat", "--artifact", path, "--seat", "Voter", "--seat-agent", agent,
            "--lab", "Test", "--seat-model", "Test Model", "--persona", "Independent",
            "--agent", "Heavy Agent", "--model", "GPT 6 Sol")


def main():
    WORKSPACE_TMP.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="verify-council-", dir=WORKSPACE_TMP) as temporary:
        root = Path(temporary)
        first = create(root, "First", "Debate")
        second = create(root, "Second", "Poll")
        assert first.name.startswith("1.)") and second.name.startswith("2.)")
        seat(first, "A")
        round_file = root / "round.md"
        round_content = b"Exact reply\r\nwith second line\n"
        round_file.write_bytes(round_content)
        command("append-round", "--artifact", first, "--source", round_file, "--agent", "Heavy Agent", "--model", "GPT 6 Sol")
        assert round_content in first.read_bytes()
        outcome_file = root / "debate-outcome.md"
        original_outcome = "The council agreed to proceed."
        original_flag = "Late vote by Tessy."
        disposition = "Uzzy accepted the late vote."
        outcome_file.write_text(original_outcome, encoding="utf-8")
        command("set-outcome", "--artifact", first, "--source", outcome_file,
                "--agent", "Heavy Agent", "--model", "GPT 6 Sol")
        flags_file = root / "flags.md"
        flags_file.write_text(original_flag, encoding="utf-8")
        command("set-flags", "--artifact", first, "--source", flags_file,
                "--agent", "Heavy Agent", "--model", "GPT 6 Sol")
        command("adjourn", "--artifact", first, "--workspace", root, "--reason", "Flag unresolved",
                "--agent", "Heavy Agent", "--model", "GPT 6 Sol", expect=1)
        assert first.exists()
        outcome_file.write_text(f"{original_outcome}\n\n{original_flag}\nDisposition: {disposition}", encoding="utf-8")
        command("set-outcome", "--artifact", first, "--source", outcome_file,
                "--agent", "Heavy Agent", "--model", "GPT 6 Sol")
        flags_file.write_text("None.", encoding="utf-8")
        command("set-flags", "--artifact", first, "--source", flags_file,
                "--agent", "Heavy Agent", "--model", "GPT 6 Sol")
        first_historical = Path(command("adjourn", "--artifact", first, "--workspace", root,
                                        "--reason", "Flag disposed", "--agent", "Heavy Agent", "--model", "GPT 6 Sol"))
        assert not first.exists() and first_historical.exists()
        closed = council.read(first_historical)
        assert original_outcome in closed["outcome"] and original_flag in closed["outcome"]
        assert disposition in closed["outcome"] and closed["flags"] == "None."
        for agent in ("A", "B"):
            seat(second, agent)
        vote_root = root / "tmp/Council/Skills/2"
        vote_root.mkdir(parents=True)
        child_a, child_b = vote_root / "A.md", vote_root / "B.md"
        child_a.write_bytes(b"Yes\r\n")
        child_b.write_bytes(b"No\n")
        command("merge-votes", "--artifact", second, "--workspace", root, "--sources", child_a, child_b,
                "--agent", "Heavy Agent", "--model", "GPT 6 Sol")
        assert not child_a.exists() and not child_b.exists()
        assert b"Yes\r\n" in second.read_bytes() and b"No\n" in second.read_bytes()
        command("tally", "--artifact", second, "--method", "majority", "--options", "Yes|No",
                "--agent", "Heavy Agent", "--model", "GPT 6 Sol")
        assert "50.0%" in council.read(second)["tally"]
        outcome_file = root / "outcome.md"
        outcome_file.write_text("Both options tied.", encoding="utf-8")
        command("set-outcome", "--artifact", second, "--source", outcome_file,
                "--agent", "Heavy Agent", "--model", "GPT 6 Sol")
        collision = root / "Archive/Historical/Council Records/Skills" / second.name.replace("_convened.md", "_adjourned.md")
        collision.parent.mkdir(parents=True, exist_ok=True)
        collision.write_text("Occupied", encoding="utf-8")
        command("adjourn", "--artifact", second, "--workspace", root, "--reason", "Decision recorded",
                "--agent", "Heavy Agent", "--model", "GPT 6 Sol", expect=1)
        assert second.exists() and collision.read_text(encoding="utf-8") == "Occupied"
        collision.unlink()
        historical = Path(command("adjourn", "--artifact", second, "--workspace", root, "--reason", "Decision recorded",
                                  "--agent", "Heavy Agent", "--model", "GPT 6 Sol"))
        assert not second.exists() and historical.exists() and historical.name.startswith("2.)")
        third = create(root, "Third", "Poll")
        assert third.name.startswith("3.)")
        restored = Path(command("reopen", "--artifact", historical, "--workspace", root, "--reason", "Another round",
                                "--agent", "Heavy Agent", "--model", "GPT 6 Sol"))
        assert restored == second and second.exists() and not historical.exists()
        for agent in ("A", "B"):
            seat(third, agent)
        vote_root = root / "tmp/Council/Skills/3"
        vote_root.mkdir(parents=True)
        child_a, child_b = vote_root / "A.md", vote_root / "B.md"
        child_a.write_bytes(b"Yes>No")
        child_b.write_bytes(b"No>Yes")
        command("merge-votes", "--artifact", third, "--workspace", root, "--sources", child_a, child_b,
                "--agent", "Heavy Agent", "--model", "GPT 6 Sol")
        command("tally", "--artifact", third, "--method", "borda", "--options", "Yes|No",
                "--agent", "Heavy Agent", "--model", "GPT 6 Sol")
        assert "Borda points" in council.read(third)["tally"]
        fourth = create(root, "Fourth", "Poll")
        seat(fourth, "A")
        vote_root = root / "tmp/Council/Skills/4"
        vote_root.mkdir(parents=True)
        child = vote_root / "A.md"
        child.write_bytes(b"Yes")
        original_read = council.read
        read_count = 0
        def mismatched_read(path):
            nonlocal read_count
            read_count += 1
            state = original_read(path)
            if read_count == 2:
                state["votes"][0]["content"] = "Tampered"
            return state
        arguments = ["council_state.py", "merge-votes", "--artifact", str(fourth), "--workspace", str(root),
                     "--sources", str(child), "--agent", "Heavy Agent", "--model", "GPT 6 Sol"]
        with patch.object(council, "read", side_effect=mismatched_read), patch.object(sys, "argv", arguments):
            assert council.main() == 1
        assert child.read_bytes() == b"Yes"
        fifth = create(root, "Fifth", "Poll")
        for agent in ("A", "B", "C", "D"):
            seat(fifth, agent)
        def start(agent):
            return command("start-vote", "--artifact", fifth, "--workspace", root, "--voter", agent,
                           "--agent", "Heavy Agent", "--model", "GPT 6 Sol")
        with ThreadPoolExecutor(max_workers=4) as executor:
            children = [Path(child) for child in executor.map(start, ("A", "B", "C", "D"))]
        starts = council.read(fifth)["vote_starts"]
        assert len(starts) == 4 and all(starts[child.stem] in child.read_text(encoding="utf-8") for child in children)
        command("start-vote", "--artifact", fifth, "--workspace", root, "--voter", "A",
                "--agent", "Heavy Agent", "--model", "GPT 6 Sol", expect=1)
        for child in children:
            with child.open("ab") as output:
                output.write(b"Vote: Yes\nReason: An independent reason.\n")
        marker = (datetime.now(timezone.utc) + timedelta(minutes=1)).isoformat().replace("+00:00", "Z")
        command("merge-votes", "--artifact", fifth, "--workspace", root, "--sources", *children,
                "--first-marker", marker, "--first-marker-event", "a" * 64,
                "--agent", "Heavy Agent", "--model", "GPT 6 Sol")
        assert all(not child.exists() for child in children)
        assert len(council.read(fifth)["vote_checks"]) == 4
        assert all("blind-proven" in check for check in council.read(fifth)["vote_checks"])
        command("tally", "--artifact", fifth, "--method", "majority", "--options", "Yes|No",
                "--agent", "Heavy Agent", "--model", "GPT 6 Sol")
        assert "100.0%" in council.read(fifth)["tally"]
        sixth = create(root, "Sixth", "Poll")
        seat(sixth, "A")
        child = Path(command("start-vote", "--artifact", sixth, "--workspace", root, "--voter", "A",
                             "--agent", "Heavy Agent", "--model", "GPT 6 Sol"))
        child.write_text("Start: incorrect (stamped by council helper)\nVote: No\n", encoding="utf-8")
        early_marker = (datetime.now(timezone.utc) - timedelta(minutes=1)).isoformat().replace("+00:00", "Z")
        command("merge-votes", "--artifact", sixth, "--workspace", root, "--sources", child,
                "--first-marker", early_marker, "--first-marker-event", "b" * 64,
                "--agent", "Heavy Agent", "--model", "GPT 6 Sol")
        assert "missing or mismatched" in council.read(sixth)["flags"]
        seventh = create(root, "Seventh", "Poll")
        seat(seventh, "A")
        child = Path(command("start-vote", "--artifact", seventh, "--workspace", root, "--voter", "A",
                             "--agent", "Heavy Agent", "--model", "GPT 6 Sol"))
        with child.open("ab") as output:
            output.write(b"Vote: Yes\n")
        command("merge-votes", "--artifact", seventh, "--workspace", root, "--sources", child,
                "--first-marker", early_marker, "--first-marker-event", "b" * 64,
                "--agent", "Heavy Agent", "--model", "GPT 6 Sol")
        assert "not before first filed marker" in council.read(seventh)["flags"]
        eighth = create(root, "Eighth", "Poll")
        seat(eighth, "A")
        child = Path(command("start-vote", "--artifact", eighth, "--workspace", root, "--voter", "A",
                             "--agent", "Heavy Agent", "--model", "GPT 6 Sol"))
        child.write_text("Vote: No\n", encoding="utf-8")
        command("merge-votes", "--artifact", eighth, "--workspace", root, "--sources", child,
                "--first-marker", marker, "--first-marker-event", "c" * 64,
                "--agent", "Heavy Agent", "--model", "GPT 6 Sol")
        assert "missing or mismatched" in council.read(eighth)["flags"]
        buzz_record = fifth.read_text(encoding="utf-8")
        assert "Verbatim Buzz council record" in buzz_record and "Root event: thread-1" in buzz_record
        assert '"platform"' not in buzz_record
        ninth = create_openbot(root, "Ninth")
        ninth_text = ninth.read_text(encoding="utf-8")
        assert "Verbatim OpenBot council record" in ninth_text and "Root task: d674e240" in ninth_text
        assert "Anchor message: c605143a" in ninth_text
        for agent in ("A", "B"):
            seat(ninth, agent)
        ob_children = [Path(command("start-vote", "--artifact", ninth, "--workspace", root, "--voter", agent,
                                    "--agent", "Mickey OpenBot Agent", "--model", "claude-opus-5-5")) for agent in ("A", "B")]
        for child in ob_children:
            with child.open("ab") as output:
                output.write(b"Vote: Yes\n")
        ob_marker_time = (datetime.now(timezone.utc) + timedelta(minutes=1)).isoformat(timespec="milliseconds").replace("+00:00", "Z")
        command("merge-votes", "--artifact", ninth, "--workspace", root, "--sources", *ob_children,
                "--first-marker", ob_marker_time, "--first-marker-event", "a" * 64,
                "--agent", "Mickey OpenBot Agent", "--model", "claude-opus-5-5", expect=1)
        assert all(child.exists() for child in ob_children)
        tenth = create(root, "Tenth", "Poll")
        seat(tenth, "A")
        buzz_child = Path(command("start-vote", "--artifact", tenth, "--workspace", root, "--voter", "A",
                                  "--agent", "Heavy Agent", "--model", "GPT 6 Sol"))
        with buzz_child.open("ab") as output:
            output.write(b"Vote: Yes" + bytes([10]))
        refused = subprocess.run([sys.executable, "-X", "utf8", str(SCRIPT), "merge-votes", "--artifact", str(tenth),
                                  "--workspace", str(root), "--sources", str(buzz_child), "--first-marker", marker,
                                  "--first-marker-event", OB_MARKER, "--agent", "Heavy Agent", "--model", "GPT 6 Sol"],
                                 capture_output=True, text=True, encoding="utf-8")
        assert refused.returncode == 1 and "64-character Buzz marker" in refused.stderr and buzz_child.exists()
        database = root / "openbot.db"
        lookup_db(database, ob_marker_time)
        code, output = run_lookup("--db", database, "--message-id", OB_MARKER, "--channel", OB_CHANNEL)
        found = json.loads(output)
        assert code == 0 and found["status"] == "ok" and found["createdAt"] == ob_marker_time and found["sequence"] == 7
        assert "SECRET-TEXT" not in output and "Vote filed" not in output
        assert run_lookup("--db", database, "--message-id", OB_MARKER, "--channel", "00000000-0000-4000-8000-000000000000")[0] == 1
        assert run_lookup("--db", database, "--message-id", "a" * 64, "--channel", OB_CHANNEL)[0] == 1
        assert run_lookup("--db", database, "--message-id", OB_MARKER)[0] == 2
        assert run_lookup("--db", root / "absent.db", "--message-id", OB_MARKER, "--channel", OB_CHANNEL)[0] == 1
        command("merge-votes", "--artifact", ninth, "--workspace", root, "--sources", *ob_children,
                "--first-marker", found["createdAt"], "--first-marker-event", found["messageId"],
                "--agent", "Mickey OpenBot Agent", "--model", "claude-opus-5-5")
        assert all(not child.exists() for child in ob_children)
        assert all("blind-proven" in check and OB_MARKER in check for check in council.read(ninth)["vote_checks"])
        aligner = Path(__file__).resolve().parents[2] / "markdown-table-aligner/scripts/align_markdown_tables.py"
        for record in (first_historical, second, third, fourth, fifth, sixth, seventh, eighth, ninth):
            result = subprocess.run([sys.executable, "-X", "utf8", str(aligner), "check", str(record), "--json"],
                                    capture_output=True, text=True, encoding="utf-8")
            assert result.returncode == 0, (record, result.stdout, result.stderr)
        print("Council state verification passed: numbering, collisions, concurrent starts, duplicate refusal, verbatim votes, timing verdicts, both tallies, lifecycle, mismatch retention, OpenBot platform and marker lookup")


if __name__ == "__main__":
    main()
