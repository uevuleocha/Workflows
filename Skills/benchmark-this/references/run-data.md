# Benchmark run data

Use the source workflow in SKILL.md to prepare one UTF-8 JSON manifest. Run the generator with `--list-roster <Doc 3>` for a current JSON roster, then copy its rows into the manifest and add the analytical fields. Use one model entry per distinct model/effort, even when many seats share it. Use readable `label` values with the effort visible (for example, "Example One (high)"). Preserve exact runtime identifiers and effort separately in `model` and `effort`. Keep optional candidates in `models` without manufacturing seats.

~~~json
{
  "date": "2026-11-21",
  "topic": "Model x Effort Comparison",
  "content_owner": "Example Owner",
  "agent": "Example Agent",
  "writing_model": "EXACT MODEL FROM THE CONFIRMATION GATE",
  "models": [
    {"model": "example-one", "effort": "high", "label": "Example One (high)"}
  ],
  "seats": [
    {
      "seat": "Lead Engineer", "agent": "Example Person", "model": "example-one",
      "effort": "high", "lab": "Example Lab", "profile": "Coder", "verdict": "Watchlist",
      "reason": "Candidate coding results are pending.", "quota_ids": ["example-weekly"]
    }
  ],
  "quota": [
    {
      "id": "example-weekly", "plan": "Example subscription", "pool": "Weekly",
      "status": "unverified", "as_of": "2026-11-21", "source": "Buzz Doc 4",
      "note": "Pool evidence needs confirmation."
    }
  ],
  "observations": [
    {
      "model": "example-one", "effort": "high", "benchmark": "intelligence-index",
      "version": "vExample", "unit": "index points", "score": null, "usd_per_task": null,
      "output_tokens": null, "minutes": null, "source": "https://artificialanalysis.ai/",
      "as_of": "2026-11-21"
    }
  ],
  "chart_gaps": {"9": "Native export unavailable."},
  "evidence_notes": ["Example only. Collect current, attributable rows before a live run."]
}
~~~

For tabular intake replace `observations` with `"observations_csv": "1.) Observations.csv"`. The UTF-8 CSV header is `model,effort,benchmark,version,unit,score,usd_per_task,output_tokens,minutes,source,as_of`. Use null, a blank CSV field, or N/A for missing values. Use one row per model, effort, benchmark. Version and unit are required even when most metrics are missing. Use stable identifiers `frontiercode`, `terminal-bench`, `analyst-agent`, `intelligence-index`, `briefcase`, `automation`, `omniscience`, and `gdp-pdf`. The Intelligence Index vs. Cost native chart uses `intelligence-index` score and cost, not a ninth numeric score. Record publisher variant mappings, exclusions and evaluation drift in `evidence_notes` with supporting URLs or paths. Unknown quota evidence can be omitted or marked unverified. Record only sourced read-only evidence. A planned Upgrade, Trial, or Retire requires verified relevant quota records.

## Role profiles

The default weights derive from the 2026-11-19 benchmark generator. Edit them in the workbook's **Role Weights** sheet for sensitivity analysis, keeping each row nonnegative and totaling 100%. Saved chat and report values reflect the original defaults. Assign the closest profile to each seat based on its actual responsibilities and state the mapping in the manifest.

- **Daily** — Intelligence 25%, FrontierCode 20%, Terminal-Bench 20%, Briefcase 15%, Automation 10%, Omniscience 10%.
- **Coder** — FrontierCode 45%, Terminal-Bench 35%, Automation 10%, Omniscience 10%.
- **Ops / COO** — Automation 40%, Terminal-Bench 30%, GDP.pdf 15%, Omniscience 15%.
- **Research** — Omniscience 40%, Briefcase 25%, Intelligence 20%, GDP.pdf 15%.
- **Briefcase** — Briefcase 45%, GDP.pdf 25%, Omniscience 15%, Intelligence 15%.

Normalize score values within a matching evaluation version and unit. If conflicting metadata exists for a scored evaluation, that evaluation is unranked until the evidence is reconciled. Blank scores do not become zero. The Pareto worksheet uses comparable index score, cost, and minutes. An observation is dominated if another matches or improves all three and strictly improves at least one. Treat mixed-effort results as descriptive.

## Run commands

Resolve paths from the active workspace, including the installed aligner path. Start with a writable workspace `tmp/` scratch directory and an existing staging images directory. Start with existing Archive/Data and Archive/Images parent directories. The run's output leaves must both be new and share the same dated name. Use `-B` to avoid creating Python bytecode in skill installs. Set `MPLCONFIGDIR` to a directory under the workspace's authorized `tmp/` if required by the runtime.

~~~text
uv run --no-project --with openpyxl --with python-pptx --with matplotlib --with wcwidth==0.2.14 python -B -X utf8 <skill>/scripts/build_deliverables.py --data "<run.json>" --roster "<Doc 3>" --images "<staged native exports>" --scratch "<workspace tmp>" --output "<Benchmarks/Data/YYYY-MM-DD - Topic>" --archive-images "<Benchmarks/Images/YYYY-MM-DD - Topic>" --aligner "<align_markdown_tables.py>" --previous "<prior xlsx or prior JSON>" --previous-label "<prior dated run>"
~~~

Use numbered PNG basenames such as `1.) FrontierCode-AA 2-0.png`. Leave unavailable slots absent and record reasons. If the previous run has a legacy workbook, transcribe only supported observations into `{"observations": [...]}` in workspace tmp, using the same metadata and citing its source. Omit `--previous` if there is no usable prior snapshot and use `--previous-label` to record why. The CLI prints the complete chat summary after successful output publication. Send that Markdown directly, then add the dated output links.

## Deterministic fixture

~~~text
uv run --no-project --with openpyxl --with python-pptx --with matplotlib --with wcwidth==0.2.14 python -B -X utf8 <skill>/scripts/test_fixture.py --scratch "<workspace tmp>" --aligner "<align_markdown_tables.py>"
~~~

This exercises JSON and CSV observations, dynamic roster intake, a prior snapshot, numeric and missing observations, report alignment, live workbook formulas, chart embedding and collision protection. It uses synthetic evidence and removes its scratch run on exit.
