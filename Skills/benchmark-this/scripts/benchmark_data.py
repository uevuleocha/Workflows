"""Validate benchmark evidence and derive comparable results."""

import csv
import json
import math
import re
import unicodedata
from datetime import date

INDEX = "intelligence-index"
CHARTS = (
    "FrontierCode-AA 2.0", "Terminal-Bench 4.0", "AA-AnalystAgent",
    "Intelligence Index", "Intelligence vs. Cost", "AA-Briefcase v1.1",
    "AutomationBench-AA", "AA-Omniscience v1.1", "GDP.pdf",
)
WEIGHTS = {
    "Daily": {INDEX: .25, "frontiercode": .20, "terminal-bench": .20, "briefcase": .15,
              "automation": .10, "omniscience": .10},
    "Coder": {"frontiercode": .45, "terminal-bench": .35, "automation": .10, "omniscience": .10},
    "Ops / COO": {"automation": .40, "terminal-bench": .30, "gdp-pdf": .15, "omniscience": .15},
    "Research": {"omniscience": .40, "briefcase": .25, INDEX: .20, "gdp-pdf": .15},
    "Briefcase": {"briefcase": .45, "gdp-pdf": .25, "omniscience": .15, INDEX: .15},
}
METRICS = ("score", "usd_per_task", "output_tokens", "minutes")
OBS_FIELDS = ("model", "effort", "benchmark", "version", "unit", *METRICS, "source", "as_of")
VERDICTS = {"Keep", "Upgrade", "Trial", "Retire", "Watchlist"}


def key(row):
    return row["model"].strip().casefold(), row["effort"].strip().casefold()


def require_text(row, *fields):
    for field in fields:
        if not isinstance(row.get(field), str) or not row[field].strip():
            raise ValueError(f"Missing or invalid {field}")


def unique(rows, make_key, description):
    result = {}
    for row in rows:
        k = make_key(row)
        if k in result:
            raise ValueError(f"Duplicate {description}: {k}")
        result[k] = row
    return result


def observations(rows):
    for row in rows:
        require_text(row, "model", "effort", "benchmark", "version", "unit", "source", "as_of")
        date.fromisoformat(row["as_of"])
        for metric in METRICS:
            value = row.get(metric)
            if value is None or (isinstance(value, str) and value.strip().upper() in {"", "N/A", "-"}):
                row[metric] = None
                continue
            number = float(value)
            if isinstance(value, bool) or not math.isfinite(number) or (metric != "score" and number < 0):
                raise ValueError(f"Invalid {metric}: {value}")
            row[metric] = number
    return unique(rows, lambda row: (*key(row), row["benchmark"]), "benchmark observation")


def roster_from_doc(path):
    source = path.read_text(encoding="utf-8-sig")
    section = re.search(r"(?ms)^## Current Roster State[ \t]*\r?\n(.*?)(?=^## |\Z)", source)
    if not section:
        raise ValueError("Current Roster State heading missing in Doc 3")
    fields = ("Seat", "Agent", "Model", "Effort", "Lab")
    headers = None
    roster = []
    for line in section[1].splitlines():
        if not line.startswith("|"):
            if roster:
                break
            continue
        cells = [cell.strip().strip(chr(96) + "*") for cell in line.strip().strip("|").split("|")]
        if headers is None:
            if set(fields).issubset(cells):
                headers = cells
            continue
        if cells and all(re.fullmatch(r":?-+:?", cell) for cell in cells):
            continue
        if len(cells) != len(headers):
            raise ValueError("Malformed Current Roster State row")
        row = {field.lower(): cells[headers.index(field)] for field in fields}
        require_text(row, "seat", "agent", "model", "effort", "lab")
        roster.append(row)
    if not roster:
        raise ValueError("Current Roster State table is empty or its schema changed")
    unique(roster, lambda r: (r["seat"], r["agent"]), "roster seat")
    return roster


EFFORTS = {"minimal", "low", "medium", "high", "xhigh", "max"}


def roster_from_openbot_doc(path):
    """Read active seats from the OpenBot roster doc's `## Roster` table (Agent, Seat, Provider, MxEL)."""
    source = path.read_text(encoding="utf-8-sig")
    section = re.search(r"(?ms)^## Roster[ \t]*\r?\n(.*?)(?=^## |\Z)", source)
    if not section:
        raise ValueError("Roster heading missing in the OpenBot roster doc")
    fields = ("Agent", "Seat", "Provider", "MxEL")
    headers = None
    roster = []
    for line in section[1].splitlines():
        if not line.startswith("|"):
            if roster:
                break
            continue
        cells = [cell.strip().strip(chr(96) + "*") for cell in line.strip().strip("|").split("|")]
        if headers is None:
            if set(fields).issubset(cells):
                headers = cells
            continue
        if cells and all(re.fullmatch(r":?-+:?", cell) for cell in cells):
            continue
        if len(cells) != len(headers):
            raise ValueError("Malformed OpenBot Roster row")
        mxel = cells[headers.index("MxEL")].split()
        if len(mxel) != 2 or mxel[1].lower() not in EFFORTS:
            raise ValueError(f"OpenBot MxEL must be '<model> <effort>': {' '.join(mxel)}")
        row = {"seat": cells[headers.index("Seat")], "agent": cells[headers.index("Agent")],
               "model": mxel[0], "effort": mxel[1], "lab": cells[headers.index("Provider")]}
        require_text(row, "seat", "agent", "model", "effort", "lab")
        roster.append(row)
    if not roster:
        raise ValueError("OpenBot Roster table is empty or its schema changed")
    unique(roster, lambda r: (r["seat"], r["agent"]), "roster seat")
    return roster


def roster_for(path):
    """Buzz Doc 3 when it has Current Roster State; otherwise the OpenBot roster doc."""
    source = path.read_text(encoding="utf-8-sig")
    if re.search(r"(?m)^## Current Roster State[ \t]*\r?$", source):
        return roster_from_doc(path)
    return roster_from_openbot_doc(path)


def platform_label(run):
    platform = run.get("platform", "buzz")
    if platform not in ("buzz", "openbot"):
        raise ValueError("platform must be buzz or openbot")
    return "OpenBot" if platform == "openbot" else "Buzz"


def load_run(path, roster_path=None):
    run = json.loads(path.read_text(encoding="utf-8-sig"))
    platform_label(run)
    require_text(run, "date", "topic", "content_owner", "agent", "writing_model")
    if date.fromisoformat(run["date"]).isoformat() != run["date"]:
        raise ValueError("Run date must be YYYY-MM-DD")
    if "observations_csv" in run:
        if "observations" in run:
            raise ValueError("Use observations or observations_csv, not both")
        with (path.parent / run["observations_csv"]).open(encoding="utf-8-sig", newline="") as handle:
            run["observations"] = list(csv.DictReader(handle))
    for row in run["models"]:
        require_text(row, "model", "effort", "label")
    models = unique(run["models"], key, "model/effort")
    if not models:
        raise ValueError("Evaluate at least one model/effort")
    obs = observations(run["observations"])
    if any(pair[:2] not in models for pair in obs):
        raise ValueError("Every observation must refer to an evaluated model/effort")
    seats = run["seats"]
    for row in seats:
        require_text(row, "seat", "agent", "model", "effort", "lab", "profile", "verdict", "reason")
        if key(row) not in models or row["profile"] not in WEIGHTS or row["verdict"] not in VERDICTS:
            raise ValueError(f"Invalid model, role profile, or verdict for {row['seat']}")
    unique(seats, lambda r: (r["seat"], r["agent"]), "seat")
    if roster_path:
        actual = {(r["seat"], r["agent"], r["lab"], *key(r)) for r in roster_for(roster_path)}
        received = {(r["seat"], r["agent"], r["lab"], *key(r)) for r in seats}
        if actual != received:
            raise ValueError(f"Manifest seats differ from Doc 3; missing={sorted(actual - received)}, extra={sorted(received - actual)}")
    quota = unique(run.get("quota", []), lambda r: r["id"], "quota pool")
    for row in quota.values():
        require_text(row, "id", "plan", "pool", "source", "as_of", "status", "note")
        date.fromisoformat(row["as_of"])
        if row["status"] not in {"verified", "stale", "unverified"}:
            raise ValueError(f"Invalid quota status for {row['id']}")
    for row in seats:
        pools = row.get("quota_ids", [])
        if any(pool_id not in quota for pool_id in pools):
            raise ValueError(f"Unknown quota pool for {row['seat']}")
        if row["verdict"] in {"Upgrade", "Trial", "Retire"} and (
            not pools or any(quota[pool_id]["status"] != "verified" for pool_id in pools)
        ):
            raise ValueError(f"{row['verdict']} for {row['seat']} needs verified relevant quota evidence")
    return run, models, obs


def comparable(rows):
    return len({(row["version"], row["unit"]) for row in rows}) == 1


def scoring(models, obs):
    used = sorted({benchmark for profile in WEIGHTS.values() for benchmark in profile})
    raw = {}
    for metric in used:
        rows = [row for row in obs.values() if row["benchmark"] == metric and row["score"] is not None]
        raw[metric] = {key(row): row["score"] for row in rows} if comparable(rows) else {}
    scores = {pair: {} for pair in models}
    for metric, values in raw.items():
        if not values:
            continue
        low, high = min(values.values()), max(values.values())
        for pair, value in values.items():
            scores[pair][metric] = 50.0 if low == high else (value - low) * 100 / (high - low)
    weighted = {}
    for pair, values in scores.items():
        weighted[pair] = {
            profile: sum(values[metric] * weight for metric, weight in weights.items())
            if weights.keys() <= values.keys() else None
            for profile, weights in WEIGHTS.items()
        }
    return raw, weighted


def index_rows(obs):
    rows = [row for row in obs.values() if row["benchmark"] == INDEX]
    return {key(row): row for row in rows} if comparable(rows) else {}


def prior_observations(path):
    if path.suffix.lower() == ".xlsx":
        from openpyxl import load_workbook

        workbook = load_workbook(path, read_only=True, data_only=True)
        try:
            data = workbook["Raw Scores"].values
            if tuple(next(data)) != OBS_FIELDS:
                raise ValueError("Prior workbook uses a legacy schema; use a sourced transcription")
            return observations([dict(zip(OBS_FIELDS, row)) for row in data])
        finally:
            workbook.close()
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    return observations(data["observations"])


def deltas(current, prior):
    result = []
    for pair in sorted(current.keys() | prior.keys()):
        new, old = current.get(pair), prior.get(pair)
        if new is None or old is None:
            result.append((*pair, "Removed" if new is None else "Added", *(None,) * len(METRICS)))
            continue
        if (new["version"], new["unit"]) != (old["version"], old["unit"]):
            status = f"Changed version/units ({old['version']} / {old['unit']} -> {new['version']} / {new['unit']})"
            result.append((*pair, status, *(None,) * len(METRICS)))
            continue
        differences = [new[m] - old[m] if new[m] is not None and old[m] is not None else None for m in METRICS]
        status = "Comparable with gaps" if None in differences else "Comparable"
        result.append((*pair, status, *differences))
    return result


def markdown_table(headers, rows, caps=None):
    """Pad ASCII cells and preserve shortened values in keyed notes."""
    def ascii_cell(value):
        text = " ".join(str(value).split())
        text = text.translate(str.maketrans({"×": "x", "–": "-", "—": "-", "→": "->", "…": "..."}))
        return unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().replace("|", "&#124;").replace(chr(96), "&#96;")

    caps = caps or (80,) * len(headers)
    raw = [list(map(ascii_cell, row)) for row in rows]
    widths = [min(cap, max([3, len(header), *(len(row[i]) for row in raw)]))
              for i, (header, cap) in enumerate(zip(headers, caps))]
    for i in range(len(headers)):
        if any(row[i] != " ".join(str(source[i]).split()) for source, row in zip(rows, raw)):
            widths[i] = max(widths[i], 24)
    while sum(widths) + 3 * len(headers) + 1 > 160:  # aim for 160; up to 175 passes
        available = [i for i, width in enumerate(widths) if width > max(len(headers[i]), 26)]
        if not available:
            break
        widths[max(available, key=widths.__getitem__)] -= 1
    notes = []
    for number, (original, row) in enumerate(zip(rows, raw), 1):
        row_id = f"R{number}"
        for i, value in enumerate(row):
            if len(value) <= widths[i] and value == " ".join(str(original[i]).split()):
                continue
            note = f" -> see note [{row_id}]"
            room = widths[i] - len(note)
            if room < 1:
                raise ValueError(f"Cannot fit table note for {headers[i]}")
            prefix = value[:room]
            if len(value) > room and " " in prefix:
                prefix = prefix.rsplit(" ", 1)[0]
            row[i] = prefix.rstrip() + note
            notes.append(f"Note [{row_id}] ({headers[i]}): {' '.join(str(original[i]).split())}")

    widths = [max(3, len(header), *(len(row[i]) for row in raw))
              for i, header in enumerate(headers)]

    def line(row):
        return "| " + " | ".join(cell.ljust(width) for cell, width in zip(row, widths)) + " |"

    table = [line(headers), line(["-" * width for width in widths]), *map(line, raw)]
    return "\n".join(table + ([""] + notes if notes else []))


def comparison_table(models, scores, indexes):
    def fmt(value, spec):
        if value is None:
            return "N/A"
        rendered = format(value, spec)
        return rendered if len(rendered) <= 9 else format(value, ".2e")

    def sort_key(pair):
        daily = scores[pair]["Daily"]
        return daily is None, -(daily or 0), models[pair]["label"].casefold()

    rows = []
    for pair in sorted(models, key=sort_key):
        measurement = indexes.get(pair, {})
        cost = fmt(measurement.get("usd_per_task"), ".2f")
        rows.append([models[pair]["label"], *(fmt(scores[pair][p], ".1f") for p in WEIGHTS),
                     "$" + cost if cost != "N/A" else cost, fmt(measurement.get("minutes"), ".1f")])
    return markdown_table(("Model x Effort", *WEIGHTS, "$/Task", "Min"), rows,
                          (40, 7, 7, 9, 8, 9, 14, 11))
