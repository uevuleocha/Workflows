import importlib.util
import json
import os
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


def create(workspace, topic, mode, *extra):
    return Path(command("create", "--workspace", workspace, "--subject", "Skills", "--topic", topic,
                        "--mode", mode, "--objective", "Select the best option", "--channel", "channel-1",
                        "--thread", "thread-1", "--anchor", "event-1", "--chair", "Chair", "--owner", "Uzo",
                        "--agent", "Heavy Agent", "--model", "GPT 6 Sol", *extra))


def check_record(path):
    """Read one Council Record through the helper and fail when it is unreadable, a second-class seat chairs, or red-team answers are missing."""
    try:
        state = council.read(Path(path).resolve())
    except (OSError, ValueError, KeyError, UnicodeError) as error:
        print(f"Council record check failed: {error}", file=sys.stderr)
        return 1
    second = council.second_class_agents(state)
    if any(council.same_agent(state["chair"], agent) for agent in second):
        print("Council record check failed: a second-class seat is the chair", file=sys.stderr)
        return 1
    if second and not council.red_team_answered(state):
        print("Council record check failed: second-class seats sit but the chair's Red Team Answers are missing", file=sys.stderr)
        return 1
    print(f"Council record check passed: {path}")
    return 0


def record_check(path):
    result = subprocess.run([sys.executable, "-X", "utf8", str(Path(__file__).resolve()), "--record", str(path)],
                            capture_output=True, text=True, encoding="utf-8")
    return result.returncode, result.stdout + result.stderr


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


def seat(path, agent, seat_class="frontier", lab="Test", label="Voter", expect=0):
    class_args = ["--class", seat_class] if seat_class else []
    return command("add-seat", "--artifact", path, "--seat", label, "--seat-agent", agent,
                   "--lab", lab, "--seat-model", "Test Model", "--persona", "Independent", *class_args,
                   "--agent", "Heavy Agent", "--model", "GPT 6 Sol", expect=expect)


def mixed_poll(root, topic, method, options, plan):
    """Build a Poll from (agent, lab, class, vote) rows with plain child files, merge and tally it, and return the record path."""
    record = create(root, topic, "Poll")
    for agent, lab, seat_class, _ in plan:
        seat(record, agent, seat_class, lab)
    vote_root = root / "tmp/Council/Skills" / str(council.read(record)["number"])
    vote_root.mkdir(parents=True)
    children = []
    for agent, _, _, vote in plan:
        child = vote_root / f"{agent}.md"
        child.write_text(f"Vote: {vote}\nReason: Fake reasoning for the test.\n", encoding="utf-8")
        children.append(child)
    command("merge-votes", "--artifact", record, "--workspace", root, "--sources", *children,
            "--agent", "Heavy Agent", "--model", "GPT 6 Sol")
    command("tally", "--artifact", record, "--method", method, "--options", options,
            "--agent", "Heavy Agent", "--model", "GPT 6 Sol")
    return record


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
        # Member classes: a record whose seats are all Frontier shows the Class column and keeps today's tally line.
        assert "Class" in fifth.read_text(encoding="utf-8").split("## Seats", 1)[1].split("\n\n", 2)[1]
        assert council.read(fifth)["tally"] == "Yes: 4/4 (100.0%); No: 0/4 (0.0%)"
        # a. Mixed majority Poll: second-class votes would flip the result but do not.
        majority = mixed_poll(root, "Mixed Majority", "majority", "A|B", [
            ("Ada", "Anthropic", "frontier", "A"), ("Oli", "OpenAI", "frontier", "A"), ("Dee", "DeepSeek", "first", "B"),
            ("Red", "DeepSeek", "second", "B"), ("Glm", "GLM", "second", "B")])
        tally = council.read(majority)["tally"]
        assert tally.startswith("A: 2/3 (66.7%); B: 1/3 (33.3%)"), tally
        assert "Deciding votes: Frontier and first-class Challenger only (3 of 5)." in tally and "Winner: A" in tally
        assert "With second-class votes counted: B would win (advisory only)" in tally, tally
        majority_text = majority.read_text(encoding="utf-8")
        assert "Challenger second class" in majority_text and "Challenger first class" in majority_text and "| Frontier " in majority_text
        assert "## Red Team Answers\n\nPending." in majority_text
        # b. The same with Borda.
        borda = mixed_poll(root, "Mixed Borda", "borda", "A|B|C", [
            ("Ada", "Anthropic", "frontier", "A>B>C"), ("Oli", "OpenAI", "frontier", "A>C>B"), ("Dee", "DeepSeek", "first", "B>A>C"),
            ("Red", "DeepSeek", "second", "B>C>A"), ("Glm", "Z.ai (GLM)", "second", "B>A>C")])
        tally = council.read(borda)["tally"]
        assert tally.startswith("A: 5 Borda points; B: 3 Borda points; C: 1 Borda points"), tally
        assert "Winner: A" in tally and "With second-class votes counted: B would win (advisory only)" in tally, tally
        unchanged = mixed_poll(root, "Mixed Unchanged", "majority", "A|B", [
            ("Ada", "Anthropic", "frontier", "A"), ("Red", "DeepSeek", "second", "A")])
        assert "With second-class votes counted: A would still win (advisory only)" in council.read(unchanged)["tally"]
        # c. A second-class chair is refused and the record stays unchanged.
        chaired = create(root, "Chaired", "Poll", "--chair-seated")
        before = chaired.read_bytes()
        seat(chaired, "Chair", "second", "DeepSeek", "Chair (seated)", expect=1)
        seat(chaired, "Chair", "second", "DeepSeek", expect=1)
        seat(chaired, "Other", "second", "DeepSeek", "Chair (seated)", expect=1)
        assert chaired.read_bytes() == before
        # d. A first-class seated chair is allowed.
        seat(chaired, "Chair", "first", "DeepSeek", "Chair (seated)")
        assert council.read(chaired)["seats"][0]["class"] == "first"
        # c2. Chair matching ignores case and surrounding spaces.
        kemi = create(root, "Kemi Chair", "Poll", "--chair", "Kemi")
        before = kemi.read_bytes()
        seat(kemi, "kemi", "second", "DeepSeek", expect=1)
        seat(kemi, "Kemi ", "second", "DeepSeek", expect=1)
        assert kemi.read_bytes() == before
        kemi_state = council.read(kemi)
        kemi_state["seats"].append({"seat": "Voter", "agent": "kemi ", "alias": "None", "lab": "DeepSeek",
                                    "model": "Test Model", "persona": "Independent", "class": "second"})
        kemi_state["red_team_answers"] = "Answered."
        council.write(kemi, kemi_state)
        code, output = record_check(kemi)
        assert code == 1 and "a second-class seat is the chair" in output, output
        # g. A class that contradicts the Lab Classes table is refused; an unlisted lab takes the given class.
        for lab, seat_class in (("Anthropic", "second"), ("openai", "first"), ("DeepSeek", "frontier"), ("GLM", "frontier"), ("Z.ai", "frontier")):
            seat(chaired, f"Mismatch {lab}", seat_class, lab, expect=1)
        seat(chaired, "Mist", "second", "Mistral")
        seat(chaired, "Unlisted", "frontier", "Unlisted Lab")
        # h. --class is required on records made by this helper version.
        seat(chaired, "Classless", None, expect=1)
        # e. Second-class seats without red-team answers fail the record check and block adjournment.
        debate = create(root, "Red Team Debate", "Debate")
        seat(debate, "Ada", "frontier", "Anthropic")
        seat(debate, "Red", "second", "DeepSeek")
        round_file.write_text("Ada: proceed.\nRed: claim X has no evidence.\n", encoding="utf-8")
        command("append-round", "--artifact", debate, "--source", round_file, "--agent", "Heavy Agent", "--model", "GPT 6 Sol")
        # i. A second-class seat cannot write the Outcome or the red-team answers.
        outcome_file.write_text("Proceed.", encoding="utf-8")
        for refused_command in ("set-outcome", "set-red-team"):
            command(refused_command, "--artifact", debate, "--source", outcome_file, "--agent", "Red", "--model", "Test Model", expect=1)
        # The acting sign-off is refused too, whatever its case: "Red Buzz Agent" is the seat Red signing off.
        before = debate.read_bytes()
        for refused_command in ("set-outcome", "set-red-team"):
            for sign_off in ("Red Buzz Agent", "red OpenBot Agent"):
                command(refused_command, "--artifact", debate, "--source", outcome_file, "--agent", sign_off, "--model", "Test Model", expect=1)
        assert debate.read_bytes() == before
        command("set-outcome", "--artifact", debate, "--source", outcome_file, "--agent", "Heavy Agent", "--model", "GPT 6 Sol")
        code, output = record_check(debate)
        assert code == 1 and "Red Team Answers are missing" in output, output
        command("adjourn", "--artifact", debate, "--workspace", root, "--reason", "Done",
                "--agent", "Heavy Agent", "--model", "GPT 6 Sol", expect=1)
        assert debate.exists()
        answers_file = root / "red-team.md"
        answers_file.write_text("Red, claim X has no evidence: accepted; the Outcome drops claim X.", encoding="utf-8")
        command("set-red-team", "--artifact", second, "--source", answers_file, "--agent", "Heavy Agent", "--model", "GPT 6 Sol", expect=1)
        command("set-red-team", "--artifact", debate, "--source", answers_file, "--agent", "Heavy Agent", "--model", "GPT 6 Sol")
        assert record_check(debate)[0] == 0
        debate_historical = Path(command("adjourn", "--artifact", debate, "--workspace", root, "--reason", "Done",
                                         "--agent", "Heavy Agent", "--model", "GPT 6 Sol"))
        assert record_check(debate_historical)[0] == 0 and "accepted; the Outcome drops claim X" in debate_historical.read_text(encoding="utf-8")
        # f. An older record without classes (version 1, written as the previous helper wrote it) still reads and verifies.
        older = create(root, "Older", "Poll")
        older_state = council.read(older)
        older_state["version"] = 1
        council.write(older, older_state)
        seat(older, "A", None)
        older_text = older.read_text(encoding="utf-8")
        assert "| Class " not in older_text and "Red Team Answers" not in older_text and "Not recorded" not in older_text
        assert "| Seat  | Real agent | Alias | Lab  | Model      | Persona     |" in older_text
        assert council.read(older)["version"] == 1 and record_check(older)[0] == 0
        seat(older, "B", "second", "DeepSeek")
        older_text = older.read_text(encoding="utf-8")
        assert "Not recorded" in older_text and "Challenger second class" in older_text and record_check(older)[0] == 1
        assert record_check(root / "absent.md")[0] == 1
        records = (first_historical, second, third, fourth, fifth, sixth, seventh, eighth, ninth, majority, borda, unchanged,
                   chaired, debate_historical, older)
        if os.environ.get("COUNCIL_SKIP_ALIGNER") == "1":
            print(f"SKIPPED: markdown-table-aligner check on {len(records)} records (COUNCIL_SKIP_ALIGNER=1). This run is NOT a full pass (exit 3).")
            return 3
        else:
            aligner = Path(__file__).resolve().parents[2] / "markdown-table-aligner/scripts/align_markdown_tables.py"
            for record in records:
                result = subprocess.run([sys.executable, "-X", "utf8", str(aligner), "check", str(record), "--json"],
                                        capture_output=True, text=True, encoding="utf-8")
                assert result.returncode == 0, (record, result.stdout, result.stderr)
        print("Council state verification passed: numbering, collisions, concurrent starts, duplicate refusal, verbatim votes, timing verdicts, both tallies, lifecycle, mismatch retention, OpenBot platform and marker lookup, member classes (class/lab checks, second-class chair refusal, advisory majority and Borda tallies, red-team answers, Outcome refusal) and older records without classes")
    return 0


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--record":
        sys.exit(check_record(sys.argv[2]))
    if len(sys.argv) != 1:
        print("Usage: verify_council_state.py [--record <council record>]", file=sys.stderr)
        sys.exit(2)
    sys.exit(main())
