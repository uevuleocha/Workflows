"""Exercise the benchmark generator with isolated, synthetic source data."""

import argparse
import csv
import json
import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from openpyxl import load_workbook
from PIL import Image
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

from benchmark_data import CHARTS, INDEX, OBS_FIELDS, WEIGHTS, deltas, key, load_run, platform_label, prior_observations, roster_for, scoring


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2), encoding="utf-8")


def fixture(root, aligner):
    images = root / "exports"
    data = root / "Data"
    archived = root / "Images"
    for folder in (images, data, archived):
        folder.mkdir()
    for i in range(1, len(CHARTS) + 1):
        Image.new("RGB", (320, 144), (i * 20, 90, 120)).save(images / f"{i}.) Fixture chart.png")
    models = [
        {"model": "fixture-one", "effort": "high", "label": "Fixture One (high)"},
        {"model": "fixture-two", "effort": "medium", "label": "Fixture Two (medium)"},
        {"model": "fixture-three", "effort": "high",
         "label": "Fixture Three (high) with a very long user-provided display name"},
    ]
    seat = dict(models[0], seat="Lead Engineer", agent="Fixture Agent", lab="Synthetic",
                profile="Coder", verdict="Keep", reason="Synthetic seat recommendation.", quota_ids=["weekly"])
    quota = dict(id="weekly", plan="Fixture Plan", pool="Weekly", status="verified", as_of="2026-01-03",
                 source="Synthetic quota observation", note="Weekly pool in fixture only.")
    roster = root / "1.) Fixture Doc 3.md"
    roster.write_text(
        "# Fixture\n\n## Current Roster State\n\n"
        "| Seat | Agent | Model | Effort | Lab |\n"
        "| --- | --- | --- | --- | --- |\n"
        "| Lead Engineer | Fixture Agent | fixture-one | high | Synthetic |\n\n"
        "Test seats: Seatless Agent\n",
        encoding="utf-8",
    )
    benchmarks = sorted({metric for weights in WEIGHTS.values() for metric in weights})
    observations = [
        dict(model=model["model"], effort=model["effort"], benchmark=metric, version="v1",
             unit="index points" if metric == INDEX else "percent",
             score=42 if metric == "automation" else 90 - i * 10,
             usd_per_task=1.2 + i, output_tokens=1000 + i * 50, minutes=3 + i,
             source="https://example.invalid/synthetic-benchmark", as_of="2026-01-03")
        for i, model in enumerate(models) for metric in benchmarks
        if (i, metric) != (2, "frontiercode")
    ]
    for row in observations:
        if row["model"] == "fixture-three" and row["benchmark"] == INDEX:
            row["minutes"] = None
    previous = root / "2.) Prior fixture.json"
    old = [dict(row, score=row["score"] - 1, as_of="2026-01-02") for row in observations if row["model"] != "fixture-three"]
    old[0]["version"] = "v0"
    write_json(previous, {"observations": old})
    manifest = root / "3.) Fixture run.json"
    config = dict(date="2026-01-03", topic="Synthetic fixture", content_owner="Fixture Owner",
                  agent="Fixture Agent", writing_model="Synthetic Fixture Model", models=models,
                  seats=[seat], quota=[quota], observations=observations)
    write_json(manifest, config)
    output = data / "2026-01-03 - Synthetic fixture"
    archive_images = archived / output.name
    env = dict(os.environ, MPLCONFIGDIR=str(root / "matplotlib"))
    script = Path(__file__).with_name("build_deliverables.py")
    command = [
        sys.executable, "-B", "-X", "utf8", str(script), "--data", str(manifest), "--roster", str(roster),
        "--images", str(images), "--output", str(output), "--archive-images", str(archive_images),
        "--scratch", str(root), "--aligner", str(aligner), "--previous", str(previous),
        "--previous-label", "2026-01-02 synthetic fixture",
    ]
    result = subprocess.run(command, capture_output=True, encoding="utf-8", env=env)
    assert result.returncode == 0, result.stderr
    table = [line for line in result.stdout.splitlines() if line.startswith("|")]
    assert [cell.strip() for cell in table[0].split("|")[1:-1]] == [
        "Model x Effort", "Daily", "Coder", "Ops / COO", "Research", "Briefcase", "$/Task", "Min",
    ]
    assert "Fixture One (high)" in table[2] and "N/A" in table[-1]
    assert all(line.isascii() and len(line) == len(table[0]) <= 160 for line in table)
    assert "see note" in table[-1] and "Weekly" in result.stdout
    assert "Keep" in result.stdout and "changed version/units" in result.stdout.lower()
    assert len(list(output.iterdir())) == 3
    assert all(file.read_bytes() == (archive_images / file.name).read_bytes() for file in images.iterdir())

    xlsx = next(output.glob("*.xlsx"))
    workbook = load_workbook(xlsx)
    try:
        for sheet, cell in [("Normalized", "B2"), ("Role Weights", "I2"), ("Role Scores", "B2"),
                            ("Cost Speed Pareto", "E2"), ("Buzz Seat Mapping", "F2")]:
            assert workbook[sheet][cell].data_type == "f", (sheet, cell)
        assert any(c.data_type == "f" for row in workbook["Run-over-Run Delta"].iter_rows() for c in row)
        assert all(c.data_type != "f" for row in workbook["Raw Scores"] for c in row)
        assert workbook["Role Weights"]["B2"].number_format == "0%"
    finally:
        workbook.close()
    deck = Presentation(next(output.glob("*.pptx")))
    assert sum(shape.shape_type == MSO_SHAPE_TYPE.PICTURE for slide in deck.slides for shape in slide.shapes) == 10
    report = next(output.glob("*.md"))
    text = report.read_text(encoding="utf-8")
    assert "\n".join(table) in text and "## Agent Provenance" in text and "## Agent Change Log" in text
    subprocess.run([sys.executable, "-B", "-X", "utf8", str(aligner), "check", str(report)], check=True)

    before = {file.name: file.read_bytes() for file in output.iterdir()}
    collision = subprocess.run(command, capture_output=True, encoding="utf-8", env=env)
    assert collision.returncode != 0 and "Refusing to overwrite" in collision.stderr
    assert before == {file.name: file.read_bytes() for file in output.iterdir()}

    run, pairs, current = load_run(manifest, roster)
    assert prior_observations(xlsx) == current
    raw, weighted = scoring(pairs, current)
    assert len(set(raw["automation"].values())) == 1
    assert weighted[key(models[0])]["Daily"] == 95
    assert weighted[key(models[2])]["Daily"] is None
    differences = deltas(current, prior_observations(previous))
    assert any(row[3].startswith("Changed version/units") and row[4] is None for row in differences)
    assert any(row[3] == "Comparable" and row[4] == 1 for row in differences)
    csv_path = root / "4.) Fixture observations.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=OBS_FIELDS)
        writer.writeheader()
        writer.writerows(observations)
    del config["observations"]
    config["observations_csv"] = csv_path.name
    write_json(manifest, config)
    assert load_run(manifest, roster)[2] == current
    quota["status"] = "stale"
    seat["verdict"] = "Upgrade"
    write_json(manifest, config)
    try:
        load_run(manifest, roster)
    except ValueError as exc:
        assert "needs verified relevant quota evidence" in str(exc)
    else:
        raise AssertionError("A stale quota claim allowed an Upgrade verdict")
    print("\n".join(table))
    openbot_doc = root / "2.) Fixture OpenBot Roster.md"
    openbot_doc.write_text(
        "\n".join([
            "# Fixture", "", "## Roster", "",
            "| Agent | Pronouns | Seat | Provider | MxEL | Stage |",
            "| --- | --- | --- | --- | --- | --- |",
            "| Fixture Agent | they/them | Lead Engineer | Synthetic | fixture-one high | set |", "",
            "| Agent | Access |", "| --- | --- |", "| Fixture Agent | full |", "",
        ]),
        encoding="utf-8",
    )
    assert roster_for(openbot_doc) == [dict(seat="Lead Engineer", agent="Fixture Agent", model="fixture-one",
                                            effort="high", lab="Synthetic")]
    assert roster_for(roster)[0]["agent"] == "Fixture Agent"
    assert platform_label({}) == "Buzz" and platform_label({"platform": "openbot"}) == "OpenBot"
    for bad in ({"platform": "slack"},):
        try:
            platform_label(bad)
        except ValueError:
            pass
        else:
            raise AssertionError("unknown platform accepted")
    assert "OpenBot" not in result.stdout and "Buzz seat verdicts" in result.stdout
    print("PASS: synthetic JSON/CSV, dynamic roster, nine native PNGs, XLSX formulas, PPTX, Markdown, prior delta, collision protection, and the OpenBot roster and label.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scratch", required=True, type=Path)
    parser.add_argument("--aligner", required=True, type=Path)
    args = parser.parse_args()
    with TemporaryDirectory(prefix="benchmark-fixture-", dir=args.scratch) as folder:
        fixture(Path(folder), args.aligner.resolve())


if __name__ == "__main__":
    main()
