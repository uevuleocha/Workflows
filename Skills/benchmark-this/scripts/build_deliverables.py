"""Build three benchmark deliverables and print the matching Buzz summary."""

import argparse
import shutil
import subprocess
import sys
from collections import Counter
from datetime import datetime
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

from benchmark_data import CHARTS, comparison_table, deltas, index_rows, key, load_run, markdown_table
from benchmark_data import platform_label, prior_observations, roster_for, scoring
from workbook import new_workbook


def native_charts(images):
    from PIL import Image

    charts = {}
    for number in range(1, len(CHARTS) + 1):
        matches = sorted(path for path in images.iterdir() if path.is_file()
                         and path.name.startswith(f"{number}.) ") and path.suffix.lower() == ".png")
        if len(matches) > 1:
            raise ValueError(f"More than one native PNG for slot {number}")
        if matches:
            with Image.open(matches[0]) as picture:
                if picture.format != "PNG":
                    raise ValueError(f"Chart slot {number} does not contain a PNG")
                picture.verify()
            charts[number] = matches[0]
    return charts


def quota_bullets(run):
    return [
        f"- **{q['plan']} / {q['pool']}** ({q['status']}, {q['as_of']}). {q['note']} Source: {q['source']}."
        for q in run.get("quota", [])
    ] or ["- Subscription evidence was unavailable for this run."]


def seat_bullets(seats, models, scores):
    lines = []
    for seat in seats:
        pair = key(seat)
        fit = scores[pair][seat["profile"]]
        fit_text = "unranked" if fit is None else f"{fit:.1f}/100"
        pools = ", ".join(seat.get("quota_ids", [])) or "unverified"
        lines.append(f"- **{seat['seat']} ({seat['agent']}) — {seat['verdict']}**. "
                     f"{models[pair]['label']} · {seat['profile']} {fit_text}. "
                     f"{seat['reason']} Quota evidence: {pools}.")
    return lines or ["- No seats supplied."]


def delta_bullets(changes, prior, previous_label, limit):
    if prior is None:
        return [f"- {previous_label}"]
    groups = Counter(status.split(" (")[0] for _, _, _, status, *_ in changes)
    result = [f"- Against {previous_label}: " + ", ".join(f"{count} {group.lower()}" for group, count in groups.items()) + "."]
    changed = 0
    for model, effort, benchmark, status, *numbers in changes:
        if changed == limit:
            break
        if not status.startswith("Comparable"):
            result.append(f"- {model} ({effort}), {benchmark} — {status}.")
        elif any(value is not None and value != 0 for value in numbers):
            values = ", ".join(f"{unit} {value:+.4g}" if value is not None else f"{unit} N/A"
                               for unit, value in zip(("score units", "USD/task", "tokens", "min"), numbers))
            result.append(f"- {model} ({effort}), {benchmark} — {values}.")
        else:
            continue
        changed += 1
    if changed == 0:
        result.append("- No measured change in the matched cells.")
    if limit < len(changes):
        result.append("- The workbook contains the full metric-by-metric comparison.")
    return result


def summary(run, models, scores, indexes, changes, prior, previous_label, limit):
    effort_levels = sorted({pair[1] for pair in models})
    effort_note = (f"Mixed effort ({', '.join(effort_levels)}). Compare matching effort first."
                   if len(effort_levels) > 1 else f"Matched effort label ({effort_levels[0]}).")
    cohort = f"## {run['topic']} — {run['date']}\n\n{len(models)} model/effort variants. {effort_note}"
    caveat = ("Role scores are cohort-relative. On percentage-based evaluations, roughly one percentage point "
              "is a noise heuristic. $/Task and Min are Artificial Analysis index measurements. "
              "Subscription usage is reported separately.")
    return "\n".join([
        cohort, "", caveat, "", comparison_table(models, scores, indexes), "",
        "### Subscription and quota", "", *quota_bullets(run), "",
        f"### {platform_label(run)} seat verdicts", "", *seat_bullets(run["seats"], models, scores), "",
        "### Changes since the prior run", "", *delta_bullets(changes, prior, previous_label, limit),
    ])


def provenance_fields(run):
    created = datetime.now().strftime("%Y-%m-%d-%H:%M:%S")
    fields = [
        ("Content owner", run["content_owner"]), ("Original writing agent", run["agent"]),
        ("Original writing LLM", run["writing_model"]), ("Created", created),
        ("Artifact role", "Dated AI model and effort benchmark snapshot"),
    ]
    event = (created, run["agent"], run["writing_model"], "Created", "Generated benchmark snapshot")
    return fields, event


def report_text(run, obs, charts, fields, event, body, archive_images):
    observations = list(obs.values())
    counts = [sum(row[field] is None for row in observations)
              for field in ("score", "usd_per_task", "output_tokens", "minutes")]
    sources = sorted({(row["source"], row["benchmark"], row["version"], row["as_of"]) for row in observations})
    image_lines = []
    for i, label in enumerate(CHARTS, 1):
        if i in charts:
            name = charts[i].name
            if archive_images:
                name = f"../../Images/{archive_images.name}/{name}"
            image_lines.append(f"- {i}. {label} — {name}")
        else:
            why = run.get("chart_gaps", {}).get(str(i), "A native export was unavailable.")
            image_lines.append(f"- {i}. {label} — N/A. {why}")
    return "\n".join([
        "# AI Model x Effort Benchmark Report", "", f"Run date — {run['date']}", "", "## Agent Provenance", "",
        markdown_table(("Field", "Value"), fields), "", body, "",
        "## Evidence and coverage", "",
        f"{len(observations)} submitted benchmark rows. Missing cells: score {counts[0]}, USD/task {counts[1]}, "
        f"output tokens {counts[2]}, minutes {counts[3]}. Entirely missing evaluations produce no observation row. "
        "The workbook preserves all captured metrics, dates, and units.",
        "", *[f"- {note}" for note in run.get("evidence_notes", [])], "",
        *[f"- {benchmark} {version} ({as_of}) — {source}" for source, benchmark, version, as_of in sources],
        "", "## Native chart exports", "", *image_lines, "",
        "## Agent Change Log", "",
        markdown_table(("Date and Time", "Agent", "Model", "Action", "Scope"), [event]), "",
    ])


def cost_plot(indexes, models):
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure

    points = [(models[pair]["label"], row["usd_per_task"], row["score"])
              for pair, row in indexes.items() if row["usd_per_task"] is not None and row["score"] is not None]
    if not points:
        return None
    fig = Figure(figsize=(11, 5), layout="constrained")
    FigureCanvasAgg(fig)
    axis = fig.subplots()
    for label, cost, score in points:
        axis.scatter(cost, score, color="#197e87", s=52)
        if len(points) <= 15:
            axis.annotate(label, (cost, score), xytext=(4, 5), textcoords="offset points", fontsize=8)
    axis.set(xlabel="API USD / task", ylabel="Intelligence Index", title="Quality and API cost")
    axis.margins(x=.16, y=.14)
    axis.grid(alpha=.25)
    data = BytesIO()
    fig.savefig(data, format="png", dpi=150)
    data.seek(0)
    return data


def new_deck(run, models, scores, indexes, charts, fields, event, changes, prior, previous_label):
    from PIL import Image
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.util import Inches, Pt

    deck = Presentation()
    deck.slide_width, deck.slide_height = Inches(13.33), Inches(7.5)
    deck.core_properties.title = f"{run['topic']} ({run['date']})"
    deck.core_properties.author = run["agent"]

    def slide(title):
        page = deck.slides.add_slide(deck.slide_layouts[6])
        page.background.fill.solid()
        page.background.fill.fore_color.rgb = RGBColor.from_string("101C2C")
        box = page.shapes.add_textbox(Inches(.65), Inches(.40), Inches(12), Inches(.8))
        paragraph = box.text_frame.paragraphs[0]
        paragraph.text = title
        paragraph.font.size = Pt(29)
        paragraph.font.bold = True
        paragraph.font.color.rgb = RGBColor.from_string("FFFFFF")
        return page

    def text_slides(title, paragraphs):
        for start in range(0, len(paragraphs), 5):
            page = slide(title)
            box = page.shapes.add_textbox(Inches(.8), Inches(1.48), Inches(11.75), Inches(5.4))
            frame = box.text_frame
            frame.word_wrap = True
            for offset, text in enumerate(paragraphs[start:start + 5]):
                p = frame.add_paragraph() if offset else frame.paragraphs[0]
                p.text = text.removeprefix("- ").replace("**", "")
                p.font.size = Pt(19)
                p.font.color.rgb = RGBColor.from_string("E4ECF3")
                p.space_after = Pt(15)

    def picture_slide(title, graphic):
        page = slide(title)
        with Image.open(graphic) as img:
            width, height = img.size
        if hasattr(graphic, "seek"):
            graphic.seek(0)
        scale = min(11.95 / width, 5.65 / height)
        width, height = width * scale, height * scale
        page.shapes.add_picture(str(graphic) if isinstance(graphic, Path) else graphic,
                                Inches((13.33 - width) / 2), Inches(1.42 + (5.65 - height) / 2),
                                width=Inches(width), height=Inches(height))

    efforts = sorted({pair[1] for pair in models})
    text_slides("AI Model x Effort Benchmark", [
        f"{run['topic']} · {run['date']}",
        f"{len(models)} variants · {len(run['seats'])} {platform_label(run)} seats · {len(charts)} native charts",
        ("Mixed efforts" if len(efforts) > 1 else "Matched effort label") + " · " + ", ".join(efforts),
        "Role scores are cohort-relative. API cost and subscription quota are separate measures.",
    ])
    plot = cost_plot(indexes, models)
    if plot is not None:
        picture_slide("Intelligence and API cost", plot)
    else:
        text_slides("Intelligence and API cost", ["No comparable index score and cost pairs were available."])
    for i, path in sorted(charts.items()):
        picture_slide(f"Native chart {i} · {CHARTS[i - 1]}", path)
    text_slides("Subscription evidence", quota_bullets(run))
    text_slides(f"{platform_label(run)} seat verdicts", seat_bullets(run["seats"], models, scores))
    text_slides("Changes since the prior run", delta_bullets(changes, prior, previous_label, 4))
    text_slides("Agent provenance", [f"{field} — {value}" for field, value in fields])
    text_slides("Agent change log", [" · ".join(event)])
    return deck


def publish(groups):
    """Reserve all output paths before copying and roll back only this invocation's writes."""
    reserved = []
    created = []
    try:
        for directory, _ in groups:
            directory.mkdir()
            reserved.append(directory)
        for directory, files in groups:
            for source in files:
                dest = directory / source.name
                with dest.open("xb") as handle:
                    created.append(dest)
                    with source.open("rb") as reader:
                        shutil.copyfileobj(reader, handle)
    except BaseException:
        for path in reversed(created):
            path.unlink()
        for directory in reversed(reserved):
            directory.rmdir()
        raise


def generate(args):
    run, models, obs = load_run(args.data, args.roster)
    raw, scores = scoring(models, obs)
    indexes = index_rows(obs)
    charts = native_charts(args.images)
    prior = prior_observations(args.previous) if args.previous else None
    changes = deltas(obs, prior) if prior is not None else []
    previous_label = args.previous_label or (
        args.previous.parent.name + " / " + args.previous.name if args.previous else "No prior snapshot was provided."
    )
    if args.archive_images:
        if args.archive_images.name != args.output.name or not args.output.name.startswith(run["date"] + " - "):
            raise ValueError("Archive images and data need identical YYYY-MM-DD - Topic folder names")
        if args.archive_images.resolve() == args.output.resolve():
            raise ValueError("Archive images and data must be distinct folders")
    outputs = [args.output] + ([args.archive_images] if args.archive_images else [])
    for folder in outputs:
        if folder.exists() or folder.is_symlink():
            raise FileExistsError(f"Refusing to overwrite {folder}")
        if not folder.parent.is_dir():
            raise ValueError(f"Output parent does not exist: {folder.parent}")
    fields, event = provenance_fields(run)
    suffix = f" ({run['date']})"
    with TemporaryDirectory(prefix="benchmark-package-", dir=args.scratch) as stage:
        folder = Path(stage)
        workbook_path = folder / f"1.) AI Model x Effort Benchmark Workbook{suffix}.xlsx"
        deck_path = folder / f"2.) AI Model x Effort Analysis & {platform_label(run)} Roster Deck{suffix}.pptx"
        report_path = folder / f"3.) AI Model x Effort Benchmark Report{suffix}.md"
        body = summary(run, models, scores, indexes, changes, prior, previous_label, 25)
        report_path.write_text(report_text(run, obs, charts, fields, event, body, args.archive_images), encoding="utf-8")
        check = subprocess.run([sys.executable, "-B", "-X", "utf8", str(args.aligner), "check", str(report_path)],
                               capture_output=True, encoding="utf-8")
        if check.returncode:
            raise ValueError(f"Markdown aligner failed ({check.returncode}): {check.stdout} {check.stderr}")
        workbook = new_workbook(models, obs, raw, indexes, run["seats"], run.get("quota", []), prior,
                                changes, fields, event, previous_label, platform_label(run))
        workbook.save(workbook_path)
        workbook.close()
        new_deck(run, models, scores, indexes, charts, fields, event, changes, prior, previous_label).save(deck_path)
        groups = [(args.output, [workbook_path, deck_path, report_path])]
        if args.archive_images:
            groups.insert(0, (args.archive_images, list(charts.values())))
        publish(groups)
    return summary(run, models, scores, indexes, changes, prior, previous_label, 5)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--list-roster", type=Path, help="Print current Doc 3 or OpenBot roster seats as JSON without writing")
    parser.add_argument("--data", type=Path)
    parser.add_argument("--roster", type=Path, help="Doc 3 or the OpenBot roster doc to reconcile against the input seats")
    parser.add_argument("--images", type=Path, help="Directory of staged native PNGs, or an empty directory")
    parser.add_argument("--output", type=Path, help="New data output directory, with an existing parent")
    parser.add_argument("--archive-images", type=Path, help="Matching new archive images directory")
    parser.add_argument("--scratch", type=Path, help="Existing temporary staging directory")
    parser.add_argument("--aligner", type=Path, help="Path to align_markdown_tables.py")
    parser.add_argument("--previous", type=Path, help="Prior generated XLSX or sourced JSON observations")
    parser.add_argument("--previous-label", help="Prior run name or precise reason it was unavailable")
    args = parser.parse_args()
    try:
        if args.list_roster:
            import json

            print(json.dumps(roster_for(args.list_roster), ensure_ascii=False, indent=2))
            return 0
        for field in ("data", "images", "output", "scratch", "aligner"):
            if getattr(args, field) is None:
                parser.error(f"--{field} is required when building deliverables")
        print(generate(args))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"Benchmark generation failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
