"""Preview, apply and restore cTrader save files from an explicit manifest."""

import argparse
import codecs
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
import sys
import tempfile

FORMATS = {".cbotset", ".indiset"}
ARRAYS = ("Lines", "Bars", "Levels")
CLASSES = {
    "CRYPTO": ("24/7", False),
    "SYNTHETICS": ("24/7", True),
    "METALZ": ("24/5", False),
    "INDICES": ("24/5", False),
    "GENERAL": (None, None),
    "BACKTESTS": (None, None),
}
SCHEDULES = ("24/7", "24/5")
OPEN_ENDED = {"all", "all assets", "every", "everything", "*"}
SLOT = re.compile(r"Asset(\d+)_(\w+)")
SLOT_IDENTITY = ("Symbol", "IsCrypto", "IsSynthetic")
NUMERIC = {"int", "long", "short", "uint", "ulong", "ushort", "byte", "sbyte", "double", "float", "decimal"}
PER_ASSET_NUMBER = re.compile(r"(?i)(?:max_?risk|max_?lot|lot_?size|allowance|be_?buffer)")
ROLE_ID = re.compile(r"(?i)(?:role|server)\w*id$")
TARGET_FIELDS = {"path", "class", "symbol", "period", "schedule", "synthetic", "slots", "asset_values",
                 "forex_symbols", "crypto_symbols", "asset_class_symbols", "overrides"}
STR = r'@"(?:[^"]|"")*"|"(?:\\.|[^"\\])*"'
COMMENT = r"//[^\r\n]*|/\*[\s\S]*?\*/"
ATTRIBUTE = re.compile(r'\[\s*Parameter(?:Attribute)?\s*\(')
PROPERTY = re.compile(
    r"\s*(?:\[[^\]\r\n]*\]\s*)*public\s+(?:(?:new|virtual|override)\s+)?"
    r"([\w.]+)\s+(\w+)\s*\{\s*get\s*;\s*set\s*;\s*\}"
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def distinct_pairs(pairs):
    out = {}
    for key, value in pairs:
        require(key not in out, f"duplicate JSON key: {key}")
        out[key] = value
    return out


def decode(raw):
    def reject_constant(value):
        raise ValueError(f"invalid JSON constant: {value}")

    return json.loads(
        raw.decode("utf-8-sig"), object_pairs_hook=distinct_pairs,
        parse_constant=reject_constant,
    )


def encode(value, bom=False):
    return (json.dumps(value, ensure_ascii=False, allow_nan=False, indent=2) + "\n").encode(
        "utf-8-sig" if bom else "utf-8"
    )


def digest(raw):
    return hashlib.sha256(raw).hexdigest() if raw is not None else None


def read_existing(path):
    return path.read_bytes() if path.exists() else None


def target_path(root, name, tool):
    path = (root / name).resolve()
    require(path.is_relative_to(root), f"path escapes save root: {name}")
    relative = path.relative_to(root)
    require(len(relative.parts) >= 2 and relative.parts[0] == tool,
            f"path is outside the selected tool: {name}")
    require(path.suffix.lower() in FORMATS, f"unsupported save format: {name}")
    require(path.name == path.name.strip() and path.stem == path.stem.strip(),
            f"filename has surrounding spaces: {name}")
    return path


def arguments(text, start):
    parts = []
    token = start
    depth = 0
    for match in re.finditer(STR + r"|[(),]", text[start:]):
        char = match.group()
        if char == ")" and depth == 0:
            parts.append(text[token:start + match.start()].strip())
            return parts, start + match.end()
        if char == "," and depth == 0:
            parts.append(text[token:start + match.start()].strip())
            token = start + match.end()
        depth += int(char == "(") - int(char == ")")
    raise ValueError("unclosed C# Parameter attribute")


def declarations(raw):
    source = raw.decode("utf-8-sig")
    source = re.sub(f"({STR})|{COMMENT}", lambda m: m.group(1) or " " * len(m.group()), source)
    masked = re.sub(STR, lambda m: " " * len(m.group()), source)
    result = {}
    for attr in ATTRIBUTE.finditer(masked):
        fields, end = arguments(source, attr.end())
        close = re.match(r"\s*\]", source[end:])
        require(close is not None, "unsupported combined C# Parameter attribute")
        prop = PROPERTY.match(source, end + close.end())
        require(prop is not None, f"unsupported C# property near offset {end}")
        kind, name = prop.groups()
        require(name not in result, f"multiple C# declarations for {name}")
        default = next((field.split("=", 1)[1].strip() for field in fields
                        if re.match(r"DefaultValue\s*=", field)), None)
        label = fields[0] if fields and re.fullmatch(STR, fields[0]) else ""
        result[name] = (kind, default, label)
    require(result, "no C# Parameter declarations found")
    return result


def scalar(value, extension):
    if extension == ".indiset" and type(value) in (bool, int, float):
        return str(value)
    return value


def enum_values(raw):
    text = raw.decode("utf-8-sig")
    text = re.sub(STR + "|" + COMMENT, " ", text)
    enums = {}
    duplicate = set()
    for match in re.finditer(r"\benum\s+(\w+)\s*(?::\s*\w+\s*)?\{([^{}]*)\}", text):
        kind, body = match.groups()
        if kind in enums:
            duplicate.add(kind)
        values = {}
        current = -1
        for definition in body.strip().rstrip(",").split(","):
            member = re.fullmatch(r"\s*(\w+)\s*(?:=\s*([+-]?[0-9]+))?\s*", definition)
            if member is None:
                break
            key, explicit = member.groups()
            current = int(explicit) if explicit is not None else current + 1
            values[key] = current
        else:
            enums[kind] = values
    return {kind: values for kind, values in enums.items() if kind not in duplicate}


def source_default(name, kind, value, enums):
    if value in ("true", "false"):
        return value == "true"
    if value is not None:
        if re.fullmatch(r"[+-]?[0-9][0-9_]*", value):
            return int(value.replace("_", ""))
        if re.fullmatch(r"[+-]?(?:[0-9][0-9_]*(?:\.[0-9_]*)?|\.[0-9_]+)"
                        r"(?:[eE][+-]?[0-9_]+)?[dDfF]?", value):
            return float(value.replace("_", "").rstrip("dDfF"))
        if kind == "string" and value.startswith('@"') and value.endswith('"'):
            return value[2:-1].replace('""', '"')
        if kind == "string" and value.startswith('"'):
            return json.loads(value)
        if kind == "Color" and re.fullmatch(r'"#[A-Fa-f0-9]{8}"', value):
            return json.loads(value)
        enum = enums.get(kind)
        if enum is not None and value.startswith(kind + ".") and value[len(kind) + 1:] in enum:
            return enum[value[len(kind) + 1:]]
    raise ValueError(f"{name} needs a reviewed serialized default for {kind}")


def code_default(spec, declarations_by_name, name, extension, enums):
    kind, default, _ = declarations_by_name[name]
    directories = set(spec.get("directories", []))
    if name in spec.get("defaults", {}):
        value = spec["defaults"][name]
    elif kind == "string" and (name in directories or name.lower().endswith(("directory", "dir"))):
        value = ""
    else:
        value = source_default(name, kind, default, enums)
    return scalar(value, extension)


def is_identity(name, kind):
    return name.endswith(("AssetClassName", "AssetClassSymbols")) or name in ("ForexSymbols", "CryptoSymbols") \
        or (kind == "bool" and re.search(r"IsCrypto$|IsSynthetic$|24_?[57]", name) is not None)


def reset_template(spec, declarations_by_name, extension, enums):
    params = {}
    unresolved = []
    for name, (kind, _, _) in declarations_by_name.items():
        try:
            params[name] = code_default(spec, declarations_by_name, name, extension, enums)
        except ValueError as error:
            if is_identity(name, kind):
                params[name] = None
            else:
                unresolved.append(str(error))
    require(not unresolved, "; ".join(unresolved))
    base = {"Parameters": params}
    if extension == ".indiset":
        base.update({key: [] for key in ARRAYS})
    else:
        base["Chart"] = {}
    return base


def validate(doc, extension, source, label):
    params = doc["Parameters"]
    require(isinstance(params, dict), f"{label}: missing Parameters object")
    require(params.keys() == source.keys(),
            f"{label}: missing keys {sorted(source.keys() - params.keys())}; "
            f"extra keys {sorted(params.keys() - source.keys())}")
    indicator = extension == ".indiset"
    if indicator:
        require(all(isinstance(doc.get(key), list) for key in ARRAYS),
                f"{label}: expected Lines, Bars and Levels arrays")
        require("Chart" not in doc and "Symbol" not in doc, f"{label}: unexpected chart block")
    else:
        chart = doc.get("Chart")
        require(isinstance(chart, dict) and all(isinstance(chart.get(key), str) and chart[key].strip()
                    for key in ("Symbol", "Period")), f"{label}: missing chart symbol or period")
    for name, (kind, _, _) in source.items():
        value = params[name]
        if indicator:
            valid = type(value) is str
            if kind == "bool":
                valid = valid and value in ("True", "False")
            if kind in ("int", "long", "short", "uint", "ulong", "ushort", "byte", "sbyte"):
                valid = valid and re.fullmatch(r"[+-]?[0-9]+", value) is not None
            if kind in ("double", "float", "decimal"):
                valid = valid and re.fullmatch(
                    r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?", value
                ) is not None
        else:
            native = {
                "bool": (bool,), "string": (str,), "int": (int,), "long": (int,),
                "short": (int,), "uint": (int,), "ulong": (int,), "ushort": (int,),
                "byte": (int,), "sbyte": (int,), "double": (int, float),
                "float": (int, float), "decimal": (int, float),
            }
            valid = type(value) in native.get(kind, (str, int))
        if kind == "Color":
            valid = valid and type(value) is str and re.fullmatch(r"#[A-Fa-f0-9]{8}", value) is not None
        require(valid, f"{label}: invalid {kind} value type for {name}")


def is_webhook(name, label):
    return "webhook" in name.lower() or "webhook" in label.lower()


def is_per_asset(name, kind, extra):
    if name in extra:
        return True
    if kind in NUMERIC:
        return PER_ASSET_NUMBER.match(name) is not None and not name.lower().endswith(("pct", "percent"))
    return kind == "string" and re.search(r"(?:Symbol|Symbols|Assets)$", name) is not None


def slot_names(source):
    return [name for name, (kind, _, _) in source.items()
            if (SLOT.fullmatch(name) and SLOT.fullmatch(name).group(2) in SLOT_IDENTITY)
            or (not SLOT.fullmatch(name) and name.endswith("IsSynthetic") and kind == "string")]


def slot_context(target, source, names, model, old, mode, default, label):
    if not names:
        require("slots" not in target, f"{label}: this tool has no asset slots")
        return {}, None
    slots = target.get("slots")
    if slots is None:
        roster = [name for name in names if name.endswith("_Symbol")]
        filled = any(isinstance(doc.get(name), str) and doc[name].strip()
                     for doc in (model, old) for name in roster)
        require(mode == "reset" or not filled,
                f"{label}: state each asset slot (symbol, schedule, synthetic); "
                "the example's slots are never copied")
        return {name: default(name) for name in names}, "code default"
    numbers = {SLOT.fullmatch(name).group(1) for name in names if SLOT.fullmatch(name)}
    require(isinstance(slots, dict) and slots.keys() <= numbers,
            f"{label}: slots must use the tool's slot numbers {sorted(numbers, key=int)}")
    values = {}
    synthetic = []
    for number, entry in slots.items():
        require(isinstance(entry, dict) and entry.keys() == {"symbol", "schedule", "synthetic"}
                and isinstance(entry["symbol"], str) and entry["symbol"].strip()
                and entry["schedule"] in SCHEDULES and type(entry["synthetic"]) is bool,
                f"{label}: slot {number} needs symbol, schedule (24/7 or 24/5) and synthetic")
        if entry["synthetic"]:
            synthetic.append(int(number))
    for name in names:
        match = SLOT.fullmatch(name)
        if match is None:
            values[name] = ", ".join(str(number) for number in sorted(synthetic))
            continue
        entry = slots.get(match.group(1))
        if entry is None:
            values[name] = default(name)
        elif match.group(2) == "Symbol":
            values[name] = entry["symbol"]
        elif match.group(2) == "IsCrypto":
            values[name] = entry["schedule"] == "24/7"
        else:
            values[name] = entry["synthetic"]
    return values, "stated slots"


def set_context(doc, target, existing, model, scope, extension, mode, source, extra, default, label):
    asset_class = target["class"]
    is_crypto = target["schedule"] == "24/7"
    params = doc["Parameters"]
    old = (existing or {}).get("Parameters", {})
    overrides = target.get("overrides", {})
    given = target.get("asset_values", {})
    context = {}
    identity = {}
    webhooks = {}
    per_asset = {}
    role_ids = []
    names = slot_names(source)
    slots, slot_source = slot_context(target, source, names, model, old, mode, default, label)
    for name, (kind, _, text) in source.items():
        if is_webhook(name, text):
            own = old.get(name)
            if mode == "reset":
                context[name] = default(name)
                webhooks[name] = "code default"
            elif isinstance(own, str) and own.strip():
                context[name] = own
                webhooks[name] = "kept (same as the example: check)" if own == model.get(name) else "kept"
            else:
                context[name] = ""
                webhooks[name] = "blank (webhook rule)"
        elif name in slots:
            context[name] = slots[name]
            identity[name] = slot_source
        elif name.endswith("IsCrypto") and kind == "bool":
            require(target["schedule"] != "mixed", f"{label}: {name} needs 24/7 or 24/5, not mixed")
            context[name] = is_crypto
            identity[name] = target["schedule"]
        elif name.endswith("IsSynthetic") and kind == "bool":
            context[name] = target["synthetic"]
            identity[name] = "synthetic" if target["synthetic"] else "not synthetic"
        elif kind == "bool" and re.search(r"24_?[57]", name):
            context[name] = target["schedule"] in ("mixed", "24/7" if re.search(r"24_?7", name) else "24/5")
            identity[name] = target["schedule"]
        elif kind == "bool" and re.search(r"(?i)crypto|synthetic", name):
            raise ValueError(f"{label}: unhandled asset flag {name}; ask the owner before writing")
        elif name.endswith("AssetClassName"):
            context[name] = asset_class
            identity[name] = "class"
        elif name.endswith("AssetClassSymbols"):
            class_key = name.removesuffix("Symbols") + "Name"
            prior = old.get(name) if old.get(class_key, asset_class) == asset_class else None
            value = target.get("asset_class_symbols", prior)
            require(isinstance(value, str) and value.strip(),
                    f"{label}: confirm asset_class_symbols for {asset_class}")
            context[name] = value
            identity[name] = "class list"
        elif name.casefold() == "debugging":
            context[name] = False
        elif scope == "class" and name in ("ForexSymbols", "CryptoSymbols"):
            continue
        elif is_per_asset(name, kind, extra):
            if mode == "propagate" and name in given:
                context[name] = given[name]
                per_asset[name] = "given"
            else:
                context[name] = default(name)
                per_asset[name] = "code default" if mode == "reset" else "code default (not copied)"
        elif ROLE_ID.search(name):
            role_ids.append(name)
    if scope == "class":
        for name, key, empty_on in (
            ("ForexSymbols", "forex_symbols", ("SYNTHETICS", "CRYPTO")),
            ("CryptoSymbols", "crypto_symbols", ("METALZ", "INDICES")),
        ):
            if name not in params:
                continue
            if asset_class in empty_on:
                require(target.get(key, "") == "", f"{label}: {key} must be empty for {asset_class}")
                context[name] = ""
            else:
                preserved = old.get(name)
                mixed = asset_class in ("GENERAL", "BACKTESTS")
                value = target.get(key, preserved if mixed else None)
                require(isinstance(value, str) and (mixed or value.strip()),
                        f"{label}: confirm {key} for {asset_class}")
                context[name] = value
            identity[name] = "class list"
    require(given.keys() <= per_asset.keys(), f"{label}: asset_values names a parameter that is not per-asset")
    require(overrides.keys() <= params.keys(), f"{label}: override names an unknown parameter")
    require(not (overrides.keys() & (context.keys() | webhooks.keys())),
            f"{label}: override conflicts with asset context, a per-asset value or a webhook")
    params.update({name: scalar(value, extension) for name, value in (overrides | context).items()})
    if extension == ".cbotset":
        old_chart = (existing or {}).get("Chart", {})
        doc["Chart"]["Symbol"] = target.get("symbol") or old_chart.get("Symbol")
        require(doc["Chart"]["Symbol"], f"{label}: give the chart symbol (there are no class anchors)")
        doc["Chart"]["Period"] = target.get("period") or old_chart.get("Period") or doc["Chart"].get("Period")
        require(doc["Chart"]["Period"], f"{label}: give the chart period")
        identity["Chart.Symbol"] = doc["Chart"]["Symbol"]
        identity["Chart.Period"] = doc["Chart"]["Period"]
    return {"identity": identity, "webhooks": webhooks, "per_asset": per_asset,
            "role_ids_from": ("code default" if mode == "reset" else "example") if role_ids else None,
            "role_ids": role_ids}

def changes(before, after):
    if before is None:
        return {"added": sorted(after), "removed": [], "changed": []}

    def flatten(doc):
        fields = {}
        for key, value in doc.items():
            if key in ("Parameters", "Chart") and isinstance(value, dict):
                fields.update({f"{key}.{sub}": entry for sub, entry in value.items()})
            else:
                fields[key] = value
        return fields

    old, new = flatten(before), flatten(after)
    return {
        "added": sorted(new.keys() - old.keys()),
        "removed": sorted(old.keys() - new.keys()),
        "changed": sorted(key for key in old.keys() & new.keys()
                          if type(old[key]) is not type(new[key]) or old[key] != new[key]),
    }

def make_plan(raw):
    spec = decode(raw)
    workspace = Path(spec["workspace"]).resolve(strict=True)
    root = Path(spec["root"]).resolve(strict=True)
    require(Path(spec["workspace"]).is_absolute() and Path(spec["root"]).is_absolute(),
            "workspace and save root must be absolute")
    require(workspace.is_dir() and root.is_dir(), "workspace and save root must be directories")
    tool = spec["tool"]
    require(tool and Path(tool).name == tool and tool not in (".", ".."), "invalid tool name")
    scope = spec["scope"]
    require(scope in ("asset", "class"), "scope must be asset or class")
    mode = spec["mode"]
    require(mode in ("reset", "propagate"), "mode must be reset (Step 1) or propagate (Step 2)")
    requested = spec.get("requested")
    require(isinstance(requested, list) and requested and all(isinstance(item, str) and item.strip()
            for item in requested), "list the assets the owner named in requested")
    require(not any(item.strip().casefold() in OPEN_ENDED for item in requested),
            "read 'all' back to the owner as an explicit list before writing")
    source_path = Path(spec["source"])
    require(source_path.is_absolute() and source_path.suffix.lower() == ".cs",
            "provide an exact absolute .cs source path")
    source_bytes = source_path.read_bytes()
    source = declarations(source_bytes)
    enums = enum_values(source_bytes)
    extra = set(spec.get("per_asset", []))
    require(extra <= source.keys(), "per_asset names an unknown parameter")
    require((set(spec.get("defaults", {})) | set(spec.get("directories", []))) <= source.keys(),
            "unknown default or directory parameter")
    require(all(source[key][0] == "string" for key in spec.get("directories", [])),
            "directory parameters must be strings")
    targets = spec["targets"]
    require(isinstance(targets, list) and targets, "provide one or more exact targets")
    require(mode == "propagate" or len(targets) == 1, "reset writes one named asset at a time")
    paths = [target_path(root, target["path"], tool) for target in targets]
    require(len(paths) == len(set(paths)), "duplicate destinations")
    extensions = {path.suffix.lower() for path in paths}
    require(len(extensions) == 1, "all targets must have the same save extension")
    extension = extensions.pop()
    require(scope != "class" or extension == ".cbotset", "class-wide tools use cBot saves")

    def default(name):
        return code_default(spec, source, name, extension, enums)

    model_bytes = None
    if mode == "propagate":
        model = target_path(root, spec["model"], tool)
        require(model.suffix.lower() == extension and model not in paths, "model must match format and stay read-only")
        model_bytes = model.read_bytes()
        require(model_bytes.startswith(codecs.BOM_UTF8), "model is missing UTF-8 BOM")
        template = decode(model_bytes)
        validate(template, extension, source, "model")
    else:
        require("model" not in spec, "reset reads defaults from source, not from an example")
        template = reset_template(spec, source, extension, enums)
    items = []
    keys = []
    for target, path in zip(targets, paths):
        require(target.keys() <= TARGET_FIELDS, f"{path}: unknown target field")
        require(mode == "propagate" or not (target.keys() & {"overrides", "asset_values"}),
                f"{path}: reset takes every value from the code; no overrides or asset values")
        require(target["class"] in CLASSES, f"{path}: unknown asset class")
        require(not (target["class"] == "SYNTHETICS" and tool in {"Uzzy PSP", "Uzzy SSMT"}),
                f"{tool} does not have a SYNTHETICS target")
        schedule, synthetic = CLASSES[target["class"]]
        mixed = ("mixed",) if scope == "class" and schedule is None else ()
        require(target.get("schedule") in SCHEDULES + mixed and type(target.get("synthetic")) is bool,
                f"{path}: state the asset's schedule (24/7 or 24/5) and synthetic (true or false)")
        require(schedule in (None, target["schedule"]) and synthetic in (None, target["synthetic"]),
                f"{path}: schedule or synthetic conflicts with {target['class']}; ask the owner")
        key = target.get("symbol") if scope == "asset" else target["class"]
        require(isinstance(key, str) and key.strip(),
                f"{path}: confirm the exact broker symbol for this asset")
        require(key in requested, f"{path}: {key} was not named by the owner")
        keys.append(key)
        previous = read_existing(path)
        existing = decode(previous) if previous is not None else None
        output = decode(encode(template))
        model_params = template["Parameters"] if mode == "propagate" else {}
        report = set_context(output, target, existing, model_params, scope, extension, mode,
                             source, extra, default, path)
        validate(output, extension, source, path)
        output_bytes = encode(output, bom=True)
        diff = changes(existing, output)
        unchanged = previous is not None and previous.startswith(codecs.BOM_UTF8) and not any(diff.values())
        action = "unchanged" if unchanged else "create" if previous is None else "update"
        candidate = previous if unchanged else output_bytes
        summary = {
            "path": str(path.relative_to(root)), "action": action,
            "class": target["class"], "symbol": output.get("Chart", {}).get("Symbol", target.get("symbol")),
            "period": output.get("Chart", {}).get("Period"), "schedule": target["schedule"],
            "synthetic": target["synthetic"], "parameters": len(source), **report,
            "from_original": diff, "from_template": changes(template, output),
            "original_sha256": digest(previous), "output_sha256": digest(candidate),
        }
        items.append((path, previous, candidate, summary))
    preview = {
        "tool": tool, "mode": mode, "requested": requested,
        "not_targeted": [item for item in requested if item not in keys],
        "source_sha256": digest(source_bytes), "model_sha256": digest(model_bytes),
        "targets": [item[3] for item in items],
    }
    preview["preview_id"] = digest(raw + encode(preview))
    return workspace, root, items, preview


def atomic_write(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, suffix=".tmp", delete=False) as handle:
        staging = Path(handle.name)
        try:
            handle.write(raw)
            handle.flush()
            handle.close()
            staging.replace(path)
        finally:
            staging.unlink(missing_ok=True)


def apply_plan(manifest, plan, expected):
    workspace, root, items, preview = plan
    require(preview["preview_id"] == expected, "preview changed; review a new plan")
    changed = [item for item in items if item[3]["action"] != "unchanged"]
    if not changed:
        return None
    tmp = workspace / "tmp"
    require(tmp.is_dir() and tmp.resolve().is_relative_to(workspace),
            "workspace tmp must exist inside the workspace")
    backups = (tmp / "ecosystem-parameter-save").resolve()
    require(backups.is_relative_to(tmp.resolve()), "backup root escapes workspace tmp")
    folder = backups / datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    folder.mkdir(parents=True)
    stored = []
    for path, original, _, summary in changed:
        relative = path.relative_to(root)
        if original is not None:
            backup = folder / "originals" / relative
            backup.parent.mkdir(parents=True, exist_ok=True)
            backup.write_bytes(original)
            require(backup.read_bytes() == original, f"backup verification failed: {relative}")
        stored.append(summary)
    receipt = folder / "receipt.json"
    receipt.write_bytes(encode({"root": str(root), "tool": preview["tool"],
                                "preview_id": expected, "targets": stored}))
    print(f"Recovery receipt: {receipt}", file=sys.stderr, flush=True)
    require(make_plan(manifest.read_bytes())[3]["preview_id"] == expected,
            "inputs changed after preview; no destination was written")
    for path, original, output, _ in changed:
        require(read_existing(path) == original, f"target changed since preview: {path}")
        atomic_write(path, output)
        require(path.read_bytes() == output, f"save verification failed: {path}")
    for path, _, output, _ in items:
        require(path.read_bytes() == output, f"final save verification failed: {path}")
    return receipt


def restore(receipt):
    spec = decode(receipt.read_bytes())
    root = Path(spec["root"]).resolve(strict=True)
    originals = (receipt.parent / "originals").resolve()
    pending = []
    for target in spec["targets"]:
        path = target_path(root, target["path"], spec["tool"])
        before = target["original_sha256"]
        output = target["output_sha256"]
        backup = None
        if before is not None:
            backup = target_path(originals, target["path"], spec["tool"]).read_bytes()
            require(digest(backup) == before, f"backup hash changed: {path}")
        current = digest(read_existing(path))
        if current != before:
            require(current == output, f"destination has newer edits: {path}")
            pending.append((path, backup, output))
    for path, backup, output in pending:
        require(digest(read_existing(path)) == output, f"destination changed before restore: {path}")
        if backup is None:
            path.unlink()
        else:
            atomic_write(path, backup)
        require(read_existing(path) == backup, f"restore verification failed: {path}")
    return {"restored": [str(item[0]) for item in pending]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", nargs="?", type=Path)
    operation = parser.add_mutually_exclusive_group()
    operation.add_argument("--apply", metavar="PREVIEW_ID")
    operation.add_argument("--restore", type=Path, metavar="RECEIPT")
    args = parser.parse_args()
    if bool(args.manifest) == bool(args.restore):
        parser.error("supply either a manifest or --restore")
    try:
        if args.restore:
            result = restore(args.restore.resolve(strict=True))
        else:
            plan = make_plan(args.manifest.read_bytes())
            result = plan[3]
            if args.apply:
                receipt = apply_plan(args.manifest, plan, args.apply)
                result["receipt"] = str(receipt) if receipt else None
                result["verified"] = True
        print(json.dumps(result, ensure_ascii=True, indent=2))
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        print(f"Parameter save: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
