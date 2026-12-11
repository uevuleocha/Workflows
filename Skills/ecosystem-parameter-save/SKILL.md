---
name: ecosystem-parameter-save
description: Write Uzzy Ecosystem cTrader .cbotset or .indiset parameter saves in two owner steps. Step 1 "Reset to defaults" reads a tool's .cs file and writes one named asset's save with every C# Parameter default. Step 2 "Propagate the example" copies an owner-filled save to only the assets the owner names, with each asset's identity set from its own context, Discord webhooks never carried between files, and per-asset numbers never copied. Use when the user invokes ecosystem-parameter-save, says "reset this asset's parameter file to the code defaults", "use it as the example for these assets", or asks to propagate, reset, generate, or organize these parameter saves with Deriv asset context, backups, and a cTrader Desktop load guide.
---

# Ecosystem Parameter Save

Use `/ecosystem-parameter-save` or the owner's own phrases below. Read both Ecosystem workspace contracts. The cTrader Parameters root on the owner's machine is `C:\Users\Admin\OneDrive\Documents\cTrader\Parameters`. Verify it exists and inspect saves and matching live cAlgo or workspace mirror declarations before writing anything. For a real run, the source must match the version cTrader will load. If live and mirror disagree on parameters, use the verified live declarations and disclose the discrepancy.

## The Two Steps

The owner works in two steps. Run the one he asks for; never run both from one request.

- **Step 1 -- Reset to defaults** (manifest `"mode": "reset"`). Owner phrases: "read <tool>.cs and reset <ASSET>'s file to the code defaults", "set the parameter file for <ASSET> to default". Write exactly one named asset. Every `[Parameter]` takes its literal C# default, so empty strings stay empty, directory paths stay empty and webhooks take their code default (empty). An existing file is overwritten after the usual backup. The only values not taken from the code are the asset-identity fields: chart symbol and period, the class name, the 24/7 or 24/5 flags and the synthetic flag. Report those separately. No overrides and no per-asset values are allowed; a default the parser cannot read (a cTrader platform enum such as `LineStyle`, a named Color, a TimeFrame) goes in `defaults` as a reviewed serialized value, checked against a real same-tool export.
- **Step 2 -- Propagate the example** (manifest `"mode": "propagate"`). Owner phrases: "use it as the example for <assets>", "now propagate this to <assets>". The owner has filled the Step 1 file in cTrader; that file is the model. Write only the assets he names in that request. There is no default roster. If he says "all", read the list back to him as explicit broker symbols and wait for his OK before writing. A target he did not name is refused.

Never chain a Step 2 onto a Step 1 in the same request: the example is only ready after the owner has filled it.

## Know The Asset

Before any write, state each target's broker symbol, class, 24/7 or 24/5, and synthetic or not. Take them from `Archive/Live/Documentation/Personal/Brokers/Deriv/1.) Deriv Asset Sheet.md` in Ecosystem and the class table below. If an asset is unknown, ambiguous, or missing from the sheet, stop and ask the owner. The helper requires `schedule` and `synthetic` on every target and refuses a value that conflicts with the class.

| Class      | Schedule | Synthetic |
| ---------- | -------- | --------- |
| CRYPTO     | 24/7     | false     |
| SYNTHETICS | 24/7     | true      |
| METALZ     | 24/5     | false     |
| INDICES    | 24/5     | false     |
| GENERAL    | state it | state it  |
| BACKTESTS  | state it | state it  |

The helper sets every flag-like parameter from that context and never copies one from the example: `IsCrypto` (the 24/7 flag, so also true for SYNTHETICS), `IsSynthetic`, any name ending in `AssetClassName` (such as `TS_AssetClassName`), 24/7 and 24/5 switches (such as Uzzy TRUTH's `Enable_24_7_QS_Engine`), and prefixed asset slots. A class-wide GENERAL or BACKTESTS save may state `"schedule": "mixed"`, which turns both switches on; a tool with a plain `IsCrypto` still needs 24/7 or 24/5. An unrecognised crypto or synthetic flag stops the run.

Asset slots (`Asset1_Symbol`, `Asset1_IsCrypto` to `Asset5_...` in Uzzy TS and Uzzy JOURNALIST, plus JOURNALIST's string `IsSynthetic` slot list) are stated per slot in `slots`. A slot not stated is cleared to its code default. If the example or the destination has any slot filled and the request states none, the helper stops: the example's slots are never copied.

## Discord Webhooks

Webhooks never cross files. A parameter whose name or label contains "Webhook" (Uzzy TS, SR, PSP, SSMT, SSSMT, JOURNALIST, including `Asset1_BullWebhook` style names) is never copied from the example. In Step 2 the target keeps its own existing webhook, or stays empty when it has none; in Step 1 it takes the code default. Overrides may not name a webhook: the owner fills webhooks himself. Server and role IDs (`BullishServerRoleID`, `BullishRoleID` and the like) may propagate. The preview marks each webhook `kept`, `kept (same as the example: check)`, `blank (webhook rule)` or `code default`, and lists propagated role IDs. The helper never prints a webhook value; never echo one in chat either.

## Per-Asset Values

Per-asset numbers are never copied from the example. Max lot, max risk, allowance, break-even buffer and similar asset-sized values, plus asset-list strings (names ending in `Symbol`, `Symbols` or `Assets` that are not slots or class lists), take the target's `asset_values` or the code default. Take `asset_values` from the Deriv Asset Sheet Block 44 in the bot's own units (Trader Uzzy v0.0.2 `MaxRiskPips` and `AllowancePips` are pips; v0.0.1 MR/ALL were price units, Block 44 In Price Terms) or ask the owner. Values with no sheet entry, such as Trader Uzzy's `BeBufferPips` (Block 48), stay at the code default unless the owner gives them. Add any tool-specific per-asset parameter the pattern misses to the manifest's `per_asset` list. The reference keeps the inventory per tool.

## Resolve Each Target

Inventory the relevant parameter folders. Use the tool's existing case, extension and naming convention. Confirm with the owner before writing if an alias, model, destination, timeframe, class assignment, or special override is ambiguous. Resolve broker symbols separately from filenames.

- Class-wide cBots use `<Tool>/<CLASS>.cbotset`. Uzzy TRUTH, Uzzy TS, Uzzy JOURNALIST and Uzzy PSP follow this convention. PSP has no SYNTHETICS target.
- Per-asset tools use `<Tool>/<CLASS>/<ASSET>.cbotset` or `.indiset`. This includes Uzzy QT, Uzzy BIAS, Uzzy M1, Uzzy KL, Uzzy SR, Uzzy TREND, Uzzy IC, Uzzy SSMT, Uzzy SSSMT and Trader Uzzy. SSMT has no SYNTHETICS target.
- Use `GENERAL` and `BACKTESTS` when requested. Preserve known legacy paths such as QT `STEP` and M1 `GOLD` when they are confirmed destinations. For new synthetic filenames, omit `Index` and `Indices` and trim trailing spaces. Examples are `STEP 3000`, `VOL 20 (1S)`, `BOOM 75`, and `CRASH 75`. Their exact broker symbols are `Step Index 3000`, `Volatility 20 (1s) Index`, `Boom 75 Index`, and `Crash 75 Index`.

There are no hard-coded assets or class anchors. A per-asset save's chart symbol is the target's broker symbol. A class-wide save's chart symbol comes from the manifest or the existing destination; with neither, the helper stops and you ask the owner. Preserve a target's existing chart period when established by evidence, or take the period the owner approves.

For tools with `AssetClassSymbols`, including PSP and SSMT, use a verified existing destination list if it belongs to the target class. For a new across-class target or a conflicting stored class, require the approved list explicitly. For class-wide tools with symbol lists, METALZ and INDICES fill `ForexSymbols` and clear `CryptoSymbols`; CRYPTO and SYNTHETICS fill `CryptoSymbols` and clear `ForexSymbols`; GENERAL preserves both lists and a new GENERAL or BACKTESTS save states both. Resolve every list from the asset sheet, existing saves and the owner. Example lists only, never defaults: metals such as XAUUSD, XAGUSD and Gold Basket; indices such as US Tech 100, US SP 500 and Wall Street 30. Do not rebuild lists from guessed filename aliases.

## Preview, Backup, Write And Verify

1. Build a dry-run manifest per tool using [the manifest reference](references/manifest.md). Put manifests and receipts containing private paths or data in the Ecosystem `tmp/` folder. Record the source, the model (Step 2), the owner's named assets in `requested`, exact target paths, each target's identity context, slots, lists and per-asset values.
2. Run `python -X utf8 <skill>/scripts/parameter_save.py <manifest.json>`. Review every target: the create/update/unchanged action, the identity block, the webhook marks, the per-asset sources, the propagated role IDs, `not_targeted`, and the changes from the model or code and from the existing target. Present a concise table of exact paths, identity values and differing fields. Obtain write approval for this plan unless the owner already explicitly approved autonomous writes for the unambiguous scope.
3. Apply with `--apply <preview-id>` using the same manifest. The helper re-plans, checks source/model and destination fingerprints, writes a timestamped byte-for-byte backup of existing targets under `<workspace>/tmp/ecosystem-parameter-save/`, and records candidate and original hashes. If cTrader or another editor could be saving to those targets, coordinate the one-editor window first. On partial failure use the receipt and the restore procedure in the reference. Keep backups through the owner's acceptance.
4. Check exit status and the applied results. Each written file must reopen as UTF-8 BOM JSON with its expected structure, exact source parameter keys, expected values/types and no enabled `DEBUGGING` master switch. Review any other tool-specific diagnostic flags explicitly.
5. Give a per-file change summary, the identity fields set for each asset, the webhook marks, verification results, and the exact backup location. End with **Where to Go & What to Load** grouped by Desktop window: Default, SYNTHETICS, METALZ, INDICES and CRYPTO as applicable. Name the tool, exact path, and instance symbol for each file. After Step 1, remind the owner to fill the file in cTrader and then say which assets to use it as the example for. Keep operational receipts in `tmp/`.

`.cbotset` uses `Chart.Symbol`, `Chart.Period` and `Parameters` containing native JSON scalar values. `.indiset` uses `Lines`, `Bars`, `Levels` arrays and `Parameters` containing only strings. Indicator booleans are exactly `"True"` or `"False"`. No Chart or Symbol block belongs at the indicator top level. Always use UTF-8 with BOM (`utf-8-sig` and an explicit BOM check).

Only the named parameter save destinations may be written. Keep `.cs`, compiled packages, cTrader `.ctr201` state and running charts untouched. Use `ecosystem-calgo-greenlight` for authorized code edits/builds and `ecosystem-default-parameter-change` for source default changes and the reset cycle. This skill reads source and prepares save files.

## Markdown Table Alignment

Visually align all Markdown pipes in a monospaced view. Limit each cell to 80 characters including its overflow marker. If it exceeds 80, shorten it at a word boundary, append a keyed pointer and place the full text below the table keyed to that row. Pad columns, correct malformed separators, and prefer ASCII within cells. Aim for roughly 160 characters per row (anything up to 175 passes) to avoid wrapping. Rendered alignment is authoritative when Unicode display width differs from raw pipe indices. Use `markdown-table-aligner` to check the skill and the final table-formatted handoff before delivery.

## Validation

- Validate the folder with `quick_validate.py` in Python UTF-8 mode, capturing stdout and stderr separately.
- Run `python -X utf8 <skill>/scripts/test_parameter_save.py` (set `PARAMETER_SAVE_TEST_DIR` to keep fixtures in the workspace `tmp/`). It covers reset with overwrite and backup, webhook kept, webhook blank, role ID propagated, unnamed target and "all" refused, unknown asset stops, no-anchor stop, slot flags set from stated context, per-asset numbers not copied, and restore.
- Run the manifest workflow in a fixture workspace on copies only, never the real Parameters folder. Exercise Step 1 then Step 2, both save formats where relevant, backup/readback, stale preview refusal, a webhook tool and a 24/7 synthetic plus a 24/5 non-synthetic asset.
- Confirm the portable Markdown table rule remains present and `markdown-table-aligner` passes for the skill and its table-formatted handoff.
- For a live run, reconcile the intended payload with the actual verified destination files and capture the separate Desktop load result when requested.
