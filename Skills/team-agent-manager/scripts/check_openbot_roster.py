"""Read-only comparison of OpenBot agent settings with the OpenBot Agent Roster doc.

Reads `projection_agents` in OpenBot's database through a read-only SQLite connection and
compares seven fields per name: provider, model, reasoningEffort, access, additionalFolders,
backupModels and chatColor against the Roster, Settings and Chat Colors tables.
The suggest-color mode reads only the document. Missing registry rows are differences.
A setting the doc does not record for an agent is
shown for that agent and counted as unverified, never as clean. Records whose name cannot be
shown safely are counted as unverified, never skipped silently. Never prints an agent record, description, or any other field.
"""

from __future__ import annotations

import argparse
import colorsys
import json
import os
import re
import sqlite3
from pathlib import Path

from roster_common import diff_line, parse_table, read_utf8, safe_name, safe_path, safe_token, section

DEFAULT_DOC = Path(r"C:\Users\Admin\Uzzys Universe\Archive\Live\Documentation\Personal\OpenBot\2.) OpenBot Agent Roster.md")
FIELDS = ("provider", "model", "reasoningEffort", "access", "additionalFolders", "backupModels", "chatColor")
# Optional roster-doc columns for the three settings; compared only when the doc has the column.
OPTIONAL_COLUMNS = {"access": ("Access",), "additionalFolders": ("Folders", "Additional folders"), "backupModels": ("Backup models", "Backups")}
LABEL = "app"


def db_path() -> Path:
    root = os.environ.get("APPDATA")
    if not root:
        raise ValueError("APPDATA is unavailable")
    return Path(root) / "OpenBot" / "openbot.db"


def load_agents(path: Path) -> dict[str, dict[str, object]]:
    """Return {name: {seven fields}} from a read-only connection; nothing else leaves this function."""
    agents, _ = load_agents_counted(path)
    return agents


def load_agents_counted(path: Path) -> tuple[dict[str, dict[str, object]], int]:
    """Like `load_agents`, also returning how many records had a name that cannot be shown safely."""
    if not path.is_file():
        raise FileNotFoundError("database not found")
    uri = path.resolve().as_uri() + "?mode=ro"
    connection = sqlite3.connect(uri, uri=True)
    try:
        connection.execute("PRAGMA query_only = ON")
        records = connection.execute("SELECT agent_json FROM projection_agents").fetchall()
    finally:
        connection.close()
    agents: dict[str, dict[str, object]] = {}
    skipped = 0
    for (raw,) in records:
        record = json.loads(raw)
        if not isinstance(record, dict):
            raise ValueError("agent record is not an object")
        name = safe_name(record.get("name"))
        if name == "[invalid name]":
            skipped += 1
            continue
        if name in agents:
            raise ValueError("duplicate agent name")
        agents[name] = {field: record.get(field) for field in FIELDS}
    return agents, skipped


def parse_roster(path: Path) -> dict[str, dict[str, str]]:
    """Merge every `Agent`-keyed table in the Roster section into one row per agent."""
    roster = section(read_utf8(path), "## Roster\n", "\n## ")
    rows: dict[str, dict[str, str]] = {}
    for block in re.split(r"\n[ \t]*\n", roster):
        for name, row in parse_table(block, "Agent", "Agent").items():
            rows.setdefault(name, {}).update(row)
    if not rows:
        raise ValueError("roster table missing")
    return rows


# The roster doc names a provider the way people say it; the app stores its own ID.
PROVIDER_ALIASES = {"z.ai (glm)": "acp", "deepseek": "deepseek"}
SLASH_MODEL = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}/([A-Za-z0-9_.\[\]-]{1,80})")


def file_provider_id(value: object) -> str:
    """Map a roster Provider cell such as `Z.ai (GLM)` to the app's provider ID (`acp`)."""
    text = str(value or "").strip()
    return safe_token(PROVIDER_ALIASES.get(text.lower(), text)).lower()


def model_id(value: object) -> str:
    """App model ID; a single `<agent>/<model>` slash form (`glm-acp-agent/glm-5.4`) keeps only the model part."""
    text = str(value or "")
    match = SLASH_MODEL.fullmatch(text)
    return safe_token(match.group(1)) if match else safe_token(text)


def split_mxel(value: object) -> tuple[str, str]:
    """`claude-opus-5-5 high` -> (`claude-opus-5-5`, `high`); a bare model has effort `default`."""
    parts = str(value or "").split()
    if len(parts) == 1:
        return safe_token(parts[0]), "default"
    if len(parts) == 2:
        return safe_token(parts[0]), safe_token(parts[1]).lower()
    return "[unsafe or absent]", "[unsafe or absent]"


def render_access(value: object) -> str:
    return safe_token(value) if value else "absent"


def render_folders(value: object) -> str:
    if not value:
        return "none"
    if not isinstance(value, list):
        return "[unsafe or absent]"
    return "; ".join(safe_path(item) for item in value)


def render_backups(value: object) -> str:
    if not value:
        return "none"
    if not isinstance(value, dict):
        return "[unsafe or absent]"
    order = value.get("order") if isinstance(value.get("order"), list) else []
    items = []
    for item in order:
        if isinstance(item, dict):
            effort = f" {safe_token(item.get('reasoningEffort'))}" if item.get("reasoningEffort") else ""
            items.append(f"{safe_token(item.get('provider'))}/{model_id(item.get('model'))}{effort}")
        else:
            items.append("[unsafe or absent]")
    automatic = "on" if value.get("automatic") is True else "off"
    return f"auto={automatic}; order=" + (" > ".join(items) if items else "none")


RENDER = {"access": render_access, "additionalFolders": render_folders, "backupModels": render_backups}


def doc_column(row: dict[str, str], field: str) -> str | None:
    for column in OPTIONAL_COLUMNS[field]:
        if column in row:
            return row[column]
    return None


def check(agents: dict[str, dict[str, object]], rows: dict[str, dict[str, str]], skipped: int = 0) -> tuple[int, int]:
    differences = unknowns = 0
    if skipped:
        print(f"Unreadable agent name | records={skipped} | status=unverified")
        unknowns += skipped
    for name in sorted(set(agents) | set(rows)):
        agent, row = agents.get(name), rows.get(name)
        if not agent or not row:
            diff_line(name, "Agent presence", "yes" if agent else "no", "yes" if row else "no", LABEL)
            differences += 1
            continue
        app_provider = safe_token(agent.get("provider")).lower()
        file_provider = file_provider_id(row.get("Provider"))
        if app_provider != file_provider:
            diff_line(name, "Provider", app_provider, file_provider, LABEL)
            differences += 1
        file_model, file_effort = split_mxel(row.get("MxEL"))
        app_model = model_id(agent.get("model"))
        app_effort = safe_token(agent.get("reasoningEffort")).lower() if agent.get("reasoningEffort") else "default"
        if app_model != file_model:
            diff_line(name, "Model", app_model, file_model, LABEL)
            differences += 1
        if app_effort != file_effort:
            diff_line(name, "Effort", app_effort, file_effort, LABEL)
            differences += 1
        shown = []
        for field, render in RENDER.items():
            observed = render(agent.get(field))
            expected = doc_column(row, field)
            if expected is None:
                shown.append(f"{field}={observed}")
            elif observed != expected.strip():
                diff_line(name, field, observed, "different" if observed.startswith("[") else expected.strip(), LABEL)
                differences += 1
        if shown:
            print(f"{name} | Not in roster doc, not compared | " + " | ".join(shown))
            unknowns += len(shown)
    return differences, unknowns


def safe_color(value: object) -> str:
    if isinstance(value, str) and re.fullmatch(r"#?[0-9A-Fa-f]{6}", value):
        return value.removeprefix("#").upper()
    return "[unsafe or absent]"


def color_section(path: Path) -> str:
    return read_utf8(path).partition("## Chat Colors\n")[2].partition("\n## ")[0]


def color_table(body: str, key: str) -> dict[str, dict[str, str]]:
    blocks = re.findall(r"(?m)(?:^\|[^\n]*\n?)+", body)
    tables = [block for block in blocks if block.split("|")[1].strip() == key]
    if not tables:
        return {}
    if len(tables) != 1:
        raise ValueError("ambiguous color table")
    table = tables[0]
    rows = parse_table(table, key, key)
    if table and len(rows) != sum(line.startswith("|") for line in table.splitlines()) - 2:
        raise ValueError("duplicate or malformed color row")
    return rows


def reserved(row: dict[str, str]) -> bool:
    return row.get("Note", "").startswith("Reserved:")


def check_colors(agents: dict[str, dict[str, object]], body: str) -> int:
    colors = {name: row for name, row in color_table(body, "Agent").items() if not reserved(row)}
    differences = 0
    for name in sorted(agents.keys() | colors.keys()):
        observed = safe_color(agents[name].get("chatColor")) if name in agents else "no agent"
        expected = safe_color(colors[name].get("Color")) if name in colors else "missing registry row"
        if observed != expected or observed.startswith("["):
            diff_line(safe_name(name), "chatColor", observed, expected, LABEL)
            differences += 1
    return differences


def distance(a: int, b: int) -> int:
    return min((a - b) % 360, (b - a) % 360)


def color_code(hue: int, lightness: int, saturation: int) -> str:
    rgb = colorsys.hls_to_rgb(hue / 360, lightness / 100, saturation / 100)
    return "".join(f"{round(channel * 255):02X}" for channel in rgb)


def suggest_color(body: str) -> str:
    """Search whole degrees in table order. A malformed rule must never yield a guess."""
    bounds = re.search(r"Hues (\d+) to (\d+) inclusive are reserved", body, re.I)
    tiers = color_table(body, "Tier")
    rows = color_table(body, "Agent")
    if not bounds or not tiers or not rows:
        raise ValueError("missing color rules")
    low, high = map(int, bounds.groups())
    if not 0 <= low <= high < 360:
        raise ValueError("invalid reserved range")

    rules = {}
    for label, row in tiers.items():
        light, sat = (row[field] for field in ("Lightness", "Saturation"))
        if not all(re.fullmatch(r"\d+%", value) for value in (light, sat)):
            raise ValueError("invalid percentage")
        level, strength, gap = int(light[:-1]), int(sat[:-1]), int(row["Smallest hue gap"])
        if (safe_name(label) != label or level in rules or not 0 < level < 100
                or not 0 < strength <= 100 or not 0 < gap <= 360):
            raise ValueError("invalid tier")
        rules[level] = label, strength, gap

    used = set()
    seats = []
    for name, row in rows.items():
        code = safe_color(row["Color"])
        if code.startswith("["):
            raise ValueError("invalid registry color")
        used.add(code)
        if reserved(row):
            continue
        hue = int(row["Hue"])
        rgb = bytes.fromhex(code)
        level = round((min(rgb) + max(rgb)) * 100 / (2 * 255))
        if level not in rules or not 0 <= hue < 360 or name != safe_name(name):
            raise ValueError("invalid registry entry")
        seats.append((hue, name, level))

    standard = next(iter(rules))
    anchors = sorted(h for h, _, level in seats if level == standard)
    # Both whole degrees adjacent to a half-degree midpoint are equally suitable.
    midpoints = set()
    for left, right in zip(anchors, anchors[1:] + anchors[:1]):
        span = (right - left) % 360
        midpoints.update(((left + span // 2) % 360, (left + (span + 1) // 2) % 360))
    for level, (label, strength, gap) in rules.items():
        occupied = [h for h, _, tier in seats if tier == level]
        choices = []
        for hue in range(360):
            if low <= hue <= high:
                continue
            clearance = min((distance(hue, h) for h in occupied), default=360)
            if clearance < gap:
                continue
            code = color_code(hue, level, strength)
            if code in used:
                continue
            # Maximize distance from Standard, then same-tier clearance, then prefer lower hue.
            spacing = min((distance(hue, h) for h in anchors), default=360)
            choices.append((level != standard and hue in midpoints, spacing, clearance, -hue, code))
        if choices:
            _, _, _, negative, code = max(choices)
            hue = -negative
            nearest = sorted(seats, key=lambda seat: (distance(hue, seat[0]), seat[0], seat[1]))[:2]
            neighbours = ", ".join(f"{name} ({h})" for h, name, _ in nearest) or "none"
            return f"{code} | hue={hue} | tier={label} | nearest={neighbours}"
    return "All tiers full. No free color."


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["check", "suggest-color"])
    parser.add_argument("--db", type=Path, default=None)
    parser.add_argument("--doc", type=Path, default=DEFAULT_DOC)
    args = parser.parse_args()
    try:
        if args.mode == "suggest-color":
            print(suggest_color(color_section(args.doc)))
            return 0
        agents, skipped = load_agents_counted(args.db or db_path())
        rows = parse_roster(args.doc)
        differences, unknowns = check(agents, rows, skipped)
        color_count = check_colors(agents, color_section(args.doc))
        differences += color_count
    except (OSError, KeyError, ValueError, sqlite3.Error, json.JSONDecodeError) as exc:
        # Never print exception text; it can contain source data.
        action = "Check" if args.mode == "check" else "Suggestion"
        print(f"{action} failed safely: {type(exc).__name__}")
        return 2
    compared = "provider, model, effort, access, folders and backups compared" if not unknowns else "provider, model and effort compared; settings missing from the roster doc not compared"
    print(f"Check complete: {len(agents)} OpenBot agents, {len(rows)} roster rows; {compared}; {color_count} chatColor differences; {differences} differences, {unknowns} unverified comparisons.")
    return 1 if differences else 0


if __name__ == "__main__":
    raise SystemExit(main())
