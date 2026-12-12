import argparse
from contextlib import contextmanager
import json
import os
import re
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path


MARKER = "\n## Council State\n\n```json\n"
NUMBER = re.compile(r"^(\d+)\.\) ")
START = re.compile(r"^Start: (\S+) \(stamped by council helper\)$")
OPENBOT_MESSAGE = re.compile(r"(?:[a-z][a-z-]*-)?[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}(?:-[a-z]+-\d+)?")
SKILL_FILE = Path(__file__).resolve().parents[1] / "SKILL.md"
CLASS_LABELS = {"frontier": "Frontier", "first": "Challenger first class", "second": "Challenger second class"}
NOT_RECORDED = "Not recorded"


@contextmanager
def record_lock(path):
    lock_path = path.with_name(f".{path.name}.lock")
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    with lock_path.open("a+b") as handle:
        handle.seek(0)
        if os.name == "nt":
            import msvcrt
            for attempt in range(100):
                try:
                    msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
                    break
                except OSError:
                    if attempt == 99:
                        raise TimeoutError("Council record lock timed out")
                    time.sleep(0.05)
        else:
            import fcntl
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX)
        try:
            if handle.read(1) == b"":
                handle.seek(0)
                handle.write(b"0")
                handle.flush()
            yield
        finally:
            handle.seek(0)
            if os.name == "nt":
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


def utc_stamp():
    return datetime.now(timezone.utc).isoformat(timespec="microseconds").replace("+00:00", "Z")


def parse_stamp(value):
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset().total_seconds() != 0:
        raise ValueError("UTC timestamp required")
    return parsed


def now():
    return datetime.now().strftime("%Y-%m-%d-%H:%M:%S")


def segment(value):
    if not value or value in {".", ".."} or re.search(r'[<>:"/\\|?*\x00-\x1f]', value):
        raise ValueError(f"Unsafe path segment: {value!r}")
    return value


def paths(workspace, subject):
    root = Path(workspace).resolve()
    subject = segment(subject)
    return root / "Archive/Live/Council Records" / subject, root / "Archive/Historical/Council Records" / subject


def log(state, args, action, scope):
    state["change_log"].append([now(), args.agent, args.model, action, scope])


def lab_classes():
    """Read the Lab Classes table from the sibling SKILL.md; return {lowercase lab name or alias: class}, or {} if unreadable."""
    try:
        text = SKILL_FILE.read_text(encoding="utf-8")
    except OSError:
        return {}
    classes = {}
    in_section = False
    for line in text.splitlines():
        if line.startswith("## "):
            in_section = line.strip() == "## Lab Classes"
            continue
        if not in_section or not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) < 2 or cells[0].lower() == "lab" or set(cells[0]) <= {"-", ":"}:
            continue
        for name in lab_names(cells[0]):
            classes[name] = cells[1]
    return classes


def lab_names(lab):
    """Return the lowercase names a lab answers to: the full cell, the name before a parenthesis, and the alias inside it."""
    lab = lab.strip().lower()
    names = {lab}
    match = re.fullmatch(r"(.*?)\s*\((.*)\)", lab)
    if match:
        names.update(part.strip() for part in match.groups() if part.strip())
    return names


def lab_class(lab):
    """Return the Lab Classes class (Frontier or Challenger) for a lab, or None when the table does not list it."""
    classes = lab_classes()
    for name in lab_names(lab):
        if name in classes:
            return classes[name]
    return None


def second_class_agents(state):
    """Return the real agent names of the record's second-class seats."""
    return {seat["agent"] for seat in state["seats"] if seat.get("class") == "second"}


def same_agent(left, right):
    """Return True when two agent names match after stripping spaces and ignoring case."""
    return left.strip().casefold() == right.strip().casefold()


def signs_as_second_class(state, sign_off):
    """Return True when an acting --agent sign-off is a second-class seat's real agent name, bare or followed by a space (for example "Red Buzz Agent")."""
    sign_off = sign_off.strip().casefold()
    for agent in second_class_agents(state):
        name = agent.strip().casefold()
        if name and (sign_off == name or sign_off.startswith(name + " ")):
            return True
    return False


def red_team_answered(state):
    """Return True when the chair's red-team answers are recorded and not Pending."""
    return state.get("red_team_answers", "").strip() not in {"", "Pending."}


def table(headers, rows, limits=None):
    limit = min(80, max(16, (115 - 3 * (len(headers) + 1)) // len(headers)))
    limits = limits or {}
    notes = []
    data = []
    for row_index, row in enumerate([headers, *rows]):
        cells = []
        for column_index, value in enumerate(row):
            cell = str(value).replace("|", "\\|").replace("\n", " ")
            cell_limit = limits.get(column_index, limit)
            if len(cell) > cell_limit:
                note_id = len(notes) + 1
                marker = f"-> see note [{note_id}]"
                prefix = cell[:cell_limit - len(marker) - 1].rstrip()
                notes.append(f"[{note_id}] Row {row_index}, column {column_index}: {cell}")
                cell = f"{prefix} {marker}".strip()
            cells.append(cell)
        data.append(cells)
    widths = [max(len(row[index]) for row in data) for index in range(len(headers))]
    lines = ["| " + " | ".join(cell.ljust(widths[index]) for index, cell in enumerate(data[0])) + " |",
             "| " + " | ".join("-" * width for width in widths) + " |"]
    lines.extend("| " + " | ".join(cell.ljust(widths[index]) for index, cell in enumerate(row)) + " |" for row in data[1:])
    if notes:
        lines.extend(["", *notes])
    return "\n".join(lines)


def block(label, content):
    opener = f"<<<COUNCIL:{label}:{len(content.encode('utf-8'))}>>>"
    if opener in content:
        raise ValueError("Transcript delimiter collision")
    return opener + "\n" + content + "\n" + f"<<<END:{label}>>>"


def render(state):
    provenance = state["provenance"]
    sections = [f"# {state['topic']}", "", f"Status: {state['status'].upper()}.",
                f"Council lifecycle: {state['lifecycle'][-1]}", "", "## Agent Provenance", "",
                table(["Field", "Value"], [[key, provenance[key]] for key in ["Content owner", "Original writing agent", "Original writing LLM", "Created", "Artifact role"]]),
                "", "## Objective", "", state["objective"], "", "## Mode", "", state["mode"],
                "", "## Thread", "", f"Channel: {state['channel']}",
                *([f"Root task: {state['thread']}", f"Anchor message: {state['anchor']}"] if state.get("platform") == "openbot"
                  else [f"Root event: {state['thread']}", f"Anchor event: {state['anchor']}"]),
                "", "## Chair", "", f"{state['chair']} ({'seated' if state['chair_seated'] else 'moderating'})",
                "", "## Seats", "", seats_table(state), ""]
    if state["mode"] == "Debate":
        sections.extend(["## Transcript", ""])
        for index, content in enumerate(state["rounds"], 1):
            sections.extend([f"### Round {index}", "", block(f"round-{index}", content), ""])
    else:
        sections.extend(["## Votes", ""])
        if state.get("vote_starts"):
            sections.extend(["## Vote Starts", "", table(["Voter", "Helper UTC start"],
                            [[agent, stamp] for agent, stamp in sorted(state["vote_starts"].items())]), ""])
        for vote in state["votes"]:
            sections.extend([f"### {vote['agent']}", "", block(f"vote-{vote['agent']}", vote["content"]), ""])
        if state.get("vote_checks"):
            sections.extend(["## Vote Checks", "", *[f"- {check}" for check in state["vote_checks"]], ""])
        sections.extend(["## Tally", "", state["tally"] or "Pending.", ""])
    if second_class_agents(state):
        sections.extend(["## Red Team Answers", "", state.get("red_team_answers") or "Pending.", ""])
    sections.extend(["## Outcome", "", state["outcome"] or "Pending.", "", "## Open Flags", "", state["flags"] or "None.", "",
                     "## Lifecycle And Reopen History", "", *[f"- {item}" for item in state["lifecycle"]], "", "## Feedback Section", ""])
    for index, entry in enumerate(state["feedback"], 1):
        sections.extend([f"### Feedback {index} — {entry['date']} — {entry['agent']} — {entry['descriptor']}", "", entry["body"], ""])
    sections.extend(["## Agent Change Log", "", table(["Date and Time", "Agent", "Model", "Action", "Scope"], state["change_log"]), ""])
    return "\n".join(sections) + MARKER + json.dumps(state, ensure_ascii=False, sort_keys=True, indent=2) + "\n```\n"


def seats_table(state):
    """Render the Seats table; the Class column appears only for records that use member classes."""
    keys = ["seat", "agent", "alias", "lab", "model", "persona"]
    if state.get("version", 1) < 2 and not any("class" in seat for seat in state["seats"]):
        return table(["Seat", "Real agent", "Alias", "Lab", "Model", "Persona"],
                     [[seat[key] for key in keys] for seat in state["seats"]])
    rows = [[seat["seat"], seat["agent"], seat["alias"], seat["lab"], CLASS_LABELS.get(seat.get("class"), NOT_RECORDED),
             seat["model"], seat["persona"]] for seat in state["seats"]]
    return table(["Seat", "Real agent", "Alias", "Lab", "Class", "Model", "Persona"], rows,
                 limits={4: max(len(label) for label in CLASS_LABELS.values())})


def read(path):
    text = path.read_bytes().decode("utf-8")
    if MARKER not in text:
        raise ValueError("Council state missing")
    state = json.loads(text.rsplit(MARKER, 1)[1].split("\n```", 1)[0])
    if render(state) != text:
        raise ValueError("Visible record differs from state")
    return state


def write(path, state, exclusive=False):
    content = render(state).encode("utf-8")
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(prefix=".council-", dir=path.parent)
    try:
        with os.fdopen(descriptor, "wb") as output:
            output.write(content)
            output.flush()
            os.fsync(output.fileno())
        for attempt in range(6):
            try:
                if exclusive:
                    if path.exists():
                        raise FileExistsError(f"Council record collision: {path}")
                    os.rename(temporary, path)
                else:
                    os.replace(temporary, path)
                break
            except PermissionError:
                if attempt == 5:
                    raise
                time.sleep(0.05 * (attempt + 1))
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def create(args):
    live, historical = paths(args.workspace, args.subject)
    topic = segment(args.topic)
    numbers = [int(match.group(1)) for folder in (live, historical) if folder.exists() for path in folder.glob("*.md") if (match := NUMBER.match(path.name))]
    number = max(numbers, default=0) + 1
    path = live / f"{number}.) {topic}_convened.md"
    if path.exists():
        raise ValueError("Council number collision")
    state = {"version": 2, "status": "convened", "subject": args.subject, "topic": topic, "number": number,
             "objective": args.objective, "mode": args.mode, "channel": args.channel, "thread": args.thread, "anchor": args.anchor,
             "chair": args.chair, "chair_seated": args.chair_seated, "seats": [], "rounds": [], "votes": [], "tally": "", "outcome": "",
             "flags": "", "feedback": [], "lifecycle": [f"{now()}: convened"], "change_log": [],
             "provenance": {"Content owner": args.owner, "Original writing agent": args.agent,
                            "Original writing LLM": args.model, "Created": datetime.now().date().isoformat(),
                            "Artifact role": "Verbatim Buzz council record"}}
    if args.platform == "openbot":
        state["platform"] = "openbot"
        state["provenance"]["Artifact role"] = "Verbatim OpenBot council record"
    log(state, args, "Created", "Council convened")
    write(path, state, exclusive=True)
    print(path)


def edit(args):
    path = Path(args.artifact).resolve()
    with record_lock(path):
        edit_locked(args, path)


def edit_locked(args, path):
    state = read(path)
    if state["status"] != "convened":
        raise ValueError("Record is not convened")
    command = args.command
    already_merged = False
    if command == "start-vote":
        if state["mode"] != "Poll" or args.voter not in {seat["agent"] for seat in state["seats"]}:
            raise ValueError("Voter is not a Poll seat")
        voter = segment(args.voter)
        if voter in state.setdefault("vote_starts", {}):
            raise ValueError("Vote already started")
        vote_root = Path(args.workspace).resolve() / "tmp/Council" / state["subject"] / str(state["number"])
        vote_root.mkdir(parents=True, exist_ok=True)
        child = vote_root / f"{voter}.md"
        stamp = utc_stamp()
        with child.open("xb") as output:
            output.write(f"Start: {stamp} (stamped by council helper)\n".encode("utf-8"))
            output.flush()
            os.fsync(output.fileno())
        state["vote_starts"][voter] = stamp
        log(state, args, "start-vote", f"{voter}: {stamp}")
        try:
            write(path, state)
        except Exception:
            child.unlink()
            raise
        print(child)
        return
    if command == "add-seat":
        if any(seat["agent"] == args.seat_agent for seat in state["seats"]):
            raise ValueError("Duplicate seat")
        if state.get("version", 1) >= 2 and not args.seat_class:
            raise ValueError("--class frontier|first|second is required for this record")
        if args.seat_class:
            listed = lab_class(args.lab)
            if listed and listed.lower() == "challenger" and args.seat_class == "frontier":
                raise ValueError(f"Lab {args.lab} is a Challenger in the Lab Classes table; use --class first or second")
            if listed and listed.lower() == "frontier" and args.seat_class != "frontier":
                raise ValueError(f"Lab {args.lab} is Frontier in the Lab Classes table; use --class frontier")
            if args.seat_class == "second" and (same_agent(args.seat_agent, state["chair"]) or "chair" in args.seat.lower()):
                raise ValueError("A second-class seat can never chair or be the seated chair")
        new_seat = {"seat": args.seat, "agent": args.seat_agent, "alias": args.alias or "None",
                    "lab": args.lab, "model": args.seat_model, "persona": args.persona}
        if args.seat_class:
            new_seat["class"] = args.seat_class
        state["seats"].append(new_seat)
        scope = args.seat_agent
    elif command == "append-round":
        if state["mode"] != "Debate":
            raise ValueError("Not a Debate")
        state["rounds"].append(Path(args.source).read_bytes().decode("utf-8"))
        scope = f"Round {len(state['rounds'])}"
    elif command == "merge-votes":
        if state["mode"] != "Poll":
            raise ValueError("Not a Poll")
        sources = [Path(source).resolve() for source in args.sources]
        expected = {seat["agent"] for seat in state["seats"]}
        if len(sources) != len(expected) or {source.stem for source in sources} != expected:
            raise ValueError("One child file per voter required")
        vote_root = Path(args.workspace).resolve() / "tmp/Council" / state["subject"] / str(state["number"])
        if any(source.parent != vote_root or not source.is_file() for source in sources):
            raise ValueError("Missing or misplaced child file")
        snapshots = {source: source.read_bytes() for source in sources}
        if state.get("vote_starts"):
            if set(state["vote_starts"]) != expected:
                raise ValueError("Every voter must run start-vote")
            if state.get("platform") == "openbot":
                if not args.first_marker_event or not OPENBOT_MESSAGE.fullmatch(args.first_marker_event):
                    raise ValueError("Verified OpenBot marker message ID required")
                if not args.first_marker:
                    raise ValueError("Verified first OpenBot marker UTC timestamp required")
            else:
                if not args.first_marker_event or not re.fullmatch(r"[0-9a-fA-F]{64}", args.first_marker_event):
                    raise ValueError("Verified 64-character Buzz marker event ID required")
                if not args.first_marker:
                    raise ValueError("Verified first Buzz marker UTC timestamp required")
            marker = parse_stamp(args.first_marker)
            checks = []
            findings = []
            for source in sources:
                content = snapshots[source].decode("utf-8")
                first = content.splitlines()[0] if content else ""
                match = START.fullmatch(first)
                expected_stamp = state["vote_starts"][source.stem]
                if not match or match.group(1) != expected_stamp:
                    verdict = "flagged: missing or mismatched Start line"
                elif parse_stamp(expected_stamp) >= marker:
                    verdict = "flagged: helper start was not before first filed marker"
                else:
                    verdict = "blind-proven by helper stamp and chair-verified marker"
                checks.append(f"{source.stem}: {verdict}; helper start {expected_stamp}; first marker {args.first_marker_event} at {args.first_marker}")
                if verdict.startswith("flagged"):
                    findings.append(checks[-1])
            state["vote_checks"] = checks
            if findings:
                prior = state["flags"].strip()
                state["flags"] = "\n".join(([prior] if prior and prior != "None." else []) + findings)
        if state["votes"]:
            existing = {vote["agent"]: vote["content"].encode("utf-8") for vote in state["votes"]}
            if existing != {source.stem: snapshots[source] for source in sources}:
                raise ValueError("Existing merged votes differ; child files retained")
            already_merged = True
        else:
            state["votes"] = [{"agent": source.stem, "content": snapshots[source].decode("utf-8")} for source in sources]
        scope = f"{len(sources)} votes"
    elif command == "tally":
        if state["mode"] != "Poll" or len(state["votes"]) != len(state["seats"]):
            raise ValueError("Poll is incomplete")
        options = [part.strip() for part in args.options.split("|")]
        if len(options) < 2 or len(set(options)) != len(options):
            raise ValueError("Distinct options required")
        advisory = second_class_agents(state)
        deciding = [vote for vote in state["votes"] if vote["agent"] not in advisory]
        all_scores = score_votes(state["votes"], options, args.method)
        if not deciding:
            raise ValueError("No deciding votes: only Frontier and first-class Challenger votes decide")
        scores = score_votes(deciding, options, args.method) if advisory else all_scores
        total = len(deciding)
        lines = ["; ".join(f"{option}: {scores[option]}/{total} ({scores[option] * 100 / total:.1f}%)" if args.method == "majority" else f"{option}: {scores[option]} Borda points" for option in options)]
        if len(deciding) != len(state["votes"]):
            winners = leaders(scores, options)
            everyone = leaders(all_scores, options)
            still = " still" if everyone == winners else ""
            lines.append(f"Deciding votes: Frontier and first-class Challenger only ({len(deciding)} of {len(state['votes'])}).")
            lines.append(f"Winner: {winners[0]}" if len(winners) == 1 else f"Result: tie between {join_names(winners)}")
            lines.append(f"With second-class votes counted: {everyone[0]} would{still} win (advisory only)" if len(everyone) == 1
                         else f"With second-class votes counted: {join_names(everyone)} would{still} tie (advisory only)")
        state["tally"] = "\n\n".join(lines)
        scope = args.method
    elif command in {"feedback", "set-outcome", "set-flags", "set-red-team"}:
        if command in {"set-outcome", "set-red-team"} and signs_as_second_class(state, args.agent):
            raise ValueError("A second-class seat can never write the Outcome or the red-team answers")
        if command == "set-red-team" and not second_class_agents(state):
            raise ValueError("No second-class seats: there are no red-team points to answer")
        content = Path(args.source).read_bytes().decode("utf-8")
        if command == "set-red-team":
            state["red_team_answers"] = content
        elif command == "feedback":
            state["feedback"].append({"date": datetime.now().date().isoformat(), "agent": args.agent, "descriptor": args.descriptor, "body": content})
        else:
            state["outcome" if command == "set-outcome" else "flags"] = content
        scope = command
    else:
        raise ValueError("Unknown edit command")
    if not already_merged:
        log(state, args, command, scope)
        write(path, state)
    if command == "merge-votes":
        verified = read(path)
        for source in sources:
            vote = next(vote["content"] for vote in verified["votes"] if vote["agent"] == source.stem)
            if vote.encode("utf-8") != snapshots[source] or source.read_bytes() != snapshots[source]:
                raise ValueError("Vote mismatch; all child files retained")
        for source in sources:
            source.unlink()
    print(path)


def score_votes(votes, options, method):
    """Validate each vote and return the majority counts or Borda points per option."""
    scores = {option: 0 for option in options}
    for vote in votes:
        content = vote["content"].strip()
        responses = [line.removeprefix("Vote:").strip() for line in content.splitlines() if line.startswith("Vote:")]
        if content.startswith("Start:") and len(responses) != 1:
            raise ValueError(f"Exactly one Vote line required: {vote['agent']}")
        response = responses[0] if responses else content
        if method == "majority":
            if response not in scores:
                raise ValueError(f"Invalid vote: {vote['agent']}")
            scores[response] += 1
        else:
            ranking = [part.strip() for part in response.split(">")]
            if len(ranking) != len(options) or set(ranking) != set(options):
                raise ValueError(f"Invalid ranking: {vote['agent']}")
            for index, option in enumerate(ranking):
                scores[option] += len(options) - index - 1
    return scores


def leaders(scores, options):
    """Return the options holding the top score, in option order (more than one means a tie)."""
    top = max(scores.values())
    return [option for option in options if scores[option] == top]


def join_names(names):
    """Join option names as 'A and B' or 'A, B and C'."""
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def lifecycle(args):
    path = Path(args.artifact).resolve()
    state = read(path)
    live, historical = paths(args.workspace, state["subject"])
    is_adjourn = args.command == "adjourn"
    source = live if is_adjourn else historical
    destination = historical if is_adjourn else live
    old_suffix = "_convened.md" if is_adjourn else "_adjourned.md"
    new_suffix = "_adjourned.md" if is_adjourn else "_convened.md"
    if path.parent != source or not path.name.endswith(old_suffix) or state["status"] != ("convened" if is_adjourn else "adjourned"):
        raise ValueError("Lifecycle source mismatch")
    target = destination / path.name.replace(old_suffix, new_suffix)
    if target.exists():
        raise ValueError("Destination collision")
    if is_adjourn:
        vote_root = Path(args.workspace).resolve() / "tmp/Council" / state["subject"] / str(state["number"])
        if not state["outcome"].strip() or state["flags"].strip() not in {"", "None."}:
            raise ValueError("Outcome or open flags block adjournment")
        if state["mode"] == "Poll" and (not state["tally"].strip() or len(state["votes"]) != len(state["seats"]) or
                                        (vote_root.exists() and any(vote_root.iterdir()))):
            raise ValueError("Missing tally, votes or remaining children block adjournment")
        if state["mode"] == "Debate" and not state["rounds"]:
            raise ValueError("No Debate rounds recorded")
        if second_class_agents(state) and not red_team_answered(state):
            raise ValueError("Second-class seats need the chair's red-team answers (set-red-team) before adjournment")
    state["status"] = "adjourned" if is_adjourn else "convened"
    state["lifecycle"].append(f"{now()}: {args.command} — {args.reason}")
    log(state, args, args.command, args.reason)
    write(path, state)
    destination.mkdir(parents=True, exist_ok=True)
    os.rename(path, target)
    print(target)


def build_parser():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ["create", "add-seat", "append-round", "start-vote", "merge-votes", "tally", "feedback", "set-outcome", "set-flags", "set-red-team", "adjourn", "reopen"]:
        command = commands.add_parser(name)
        command.add_argument("--agent", required=True)
        command.add_argument("--model", required=True)
        if name != "create":
            command.add_argument("--artifact", required=True)
        if name in {"create", "start-vote", "merge-votes", "adjourn", "reopen"}:
            command.add_argument("--workspace", required=True)
        if name == "create":
            for field in ["subject", "topic", "objective", "channel", "thread", "anchor", "chair", "owner"]:
                command.add_argument(f"--{field}", required=True)
            command.add_argument("--mode", choices=["Debate", "Poll"], required=True)
            command.add_argument("--chair-seated", action="store_true")
            command.add_argument("--platform", choices=["buzz", "openbot"], default="buzz")
        elif name == "add-seat":
            for field in ["seat", "seat-agent", "lab", "seat-model", "persona"]:
                command.add_argument(f"--{field}", required=True)
            command.add_argument("--alias", default="")
            command.add_argument("--class", dest="seat_class", choices=["frontier", "first", "second"])
        elif name in {"append-round", "feedback", "set-outcome", "set-flags", "set-red-team"}:
            command.add_argument("--source", required=True)
            if name == "feedback":
                command.add_argument("--descriptor", required=True)
        elif name == "start-vote":
            command.add_argument("--voter", required=True)
        elif name == "merge-votes":
            command.add_argument("--sources", nargs="+", required=True)
            command.add_argument("--first-marker")
            command.add_argument("--first-marker-event")
        elif name == "tally":
            command.add_argument("--method", choices=["majority", "borda"], required=True)
            command.add_argument("--options", required=True)
        else:
            command.add_argument("--reason", required=True)
    return parser


def main():
    args = build_parser().parse_args()
    try:
        if args.command == "create":
            create(args)
        elif args.command in {"adjourn", "reopen"}:
            lifecycle(args)
        else:
            edit(args)
    except (OSError, ValueError, KeyError, UnicodeError) as error:
        print(f"Council error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
