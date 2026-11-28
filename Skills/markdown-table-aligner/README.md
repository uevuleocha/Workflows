# Markdown Table Aligner

Checks and deterministically pads Markdown pipe tables using Unicode display width while preserving content and bytes outside proven tables. Invoke it after table content is authored and before a Markdown artifact is saved or serialized.

A clean check is authoritative for monospaced Unicode display-column alignment; renderer-specific pixel offsets are not padding failures.

## Related skills

- Called by applicable durable-artifact authoring and finalization skills.
- Run from the Workflows root with `uv run --no-project --with 'wcwidth==0.2.14' python -X utf8 Skills/markdown-table-aligner/scripts/align_markdown_tables.py check <source.md> --json` for Unicode `17.0.0` data without changing a shared Python environment.
- Pairs with `global-sync` for cross-agent installation.
