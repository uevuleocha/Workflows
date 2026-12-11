# Parameter Save Manifest

Use one manifest per tool. Use absolute paths for `workspace`, `root`, and `source`. The root must exist. `model` and each target `path` are relative to `root` when written like the example. Absolute model/target paths must still resolve inside the root. Every path starts with the same exact tool directory after resolution. Use forward slashes in JSON. Require the same save extension for all targets.

Step 2 (propagate) example:

```json
{
  "workspace": "C:/example/Ecosystem",
  "root": "C:/example/cTrader/Parameters",
  "tool": "Trader Uzzy",
  "scope": "asset",
  "mode": "propagate",
  "source": "C:/example/cAlgo/Trader Uzzy.cs",
  "model": "Trader Uzzy/METALZ/GOLD.cbotset",
  "requested": ["Step Index 500"],
  "targets": [
    {
      "path": "Trader Uzzy/SYNTHETICS/STEP 500.cbotset",
      "class": "SYNTHETICS",
      "symbol": "Step Index 500",
      "schedule": "24/7",
      "synthetic": true,
      "period": "m1",
      "asset_values": {"MaxRiskPips": 200.0, "AllowancePips": 100.0}
    }
  ]
}
```

Step 1 (reset) uses `"mode": "reset"`, no `model`, exactly one target, and no `overrides` or `asset_values`.

- `mode` is `reset` (Step 1) or `propagate` (Step 2). For reset, use `defaults` only for reviewed serialized values the source parser cannot resolve, such as a cTrader platform enum (`LineStyle.Solid` is `0`, `LineStyle.Dots` is `1`), a named Color or a TimeFrame. Same-file enum declarations with implicit or decimal-integer values and eight-digit hex Color literals are resolved directly. Keep the referenced encoding evidence (a real same-tool export) with the run. `directories` may list additional string properties that are directory paths; names ending in Directory or Dir are empty automatically.
- `requested` lists the assets the owner named in this request, as exact broker symbols for scope `asset` or class names for scope `class`. Every target's key must be in it. "all", "every" or "*" is refused: read the list back to the owner first. The preview's `not_targeted` shows named assets with no target.
- Every target states `class`, `schedule` (`24/7` or `24/5`; `mixed` only for a class-wide GENERAL or BACKTESTS save) and `synthetic` (`true` or `false`). Pure classes must match the class table. Scope `asset` targets also state `symbol`, the exact broker symbol, which becomes the chart symbol. A class-wide target's chart symbol comes from `symbol` or the existing destination; there is no class anchor. Specify `period` to override the existing destination value or the model period; a new cBot without either needs it.
- `slots` (tools with `Asset1_Symbol` style slots) maps a slot number to `{"symbol": ..., "schedule": ..., "synthetic": ...}`. Unlisted slots clear to the code default. Required in Step 2 whenever the example or the destination has a filled slot.
- `asset_values` (Step 2 only) gives per-asset values. Each name must be a per-asset parameter (the built-in pattern or the manifest's `per_asset` list); anything not given takes the code default, never the example's value.
- Set `asset_class_symbols` to the approved comma-separated broker-symbol list for a tool with `AssetClassSymbols` when the destination has no verified list for its class. Set `forex_symbols` and/or `crypto_symbols` where the tool exposes those parameters and a nonempty class list is required. The empty side is derived for pure classes. For GENERAL/BACKTESTS, existing destination lists are used by default and each exposed list needs explicit context on a new save.
- Use per-target `overrides` (Step 2 only) for other reviewed properties. The helper rejects an override of an identity field, a per-asset value or a webhook.
- Preview hashes bind the manifest, source and input files, including destination bytes. A target whose payload is already equal keeps its current bytes. The helper prints paths, identity values, webhook marks and hashes, never webhook or other parameter values.

## Inventory (live cAlgo sources, 2026-12-10)

| Tool            | Webhooks (never copied)                    | Per-asset values                      |
| --------------- | ------------------------------------------ | ------------------------------------- |
| Trader Uzzy     | none                                       | MaxRiskPips, AllowancePips (Block 44) |
| Trader Uzzy     | --                                         | BeBufferPips (Block 48; code default) |
| Uzzy SR         | SupportWebhookUrl, ResistanceWebhookUrl    | none                                  |
| Uzzy PSP        | Bullish/BearishWebhookUrl                  | AssetClassSymbols is a class list     |
| Uzzy SSMT       | Bullish/BearishWebhookUrl                  | AssetClassSymbols is a class list     |
| Uzzy SSSMT      | Bullish/BearishWebhookUrl                  | none                                  |
| Uzzy TS         | Bullish/BearishWebhook, Asset1-5 Bull/Bear | slots Asset1-5_Symbol                 |
| Uzzy JOURNALIST | Bullish/BearishWebhook, Asset1-5 Bull/Bear | slots Asset1-5 Symbol/IsCrypto        |
| Uzzy TRUTH      | none                                       | HistoryAssets (asset list)            |

The `...Allowance` parameters in Uzzy SR, KL, M1, PSP and SSSMT are multipliers of a candle or zone range, not asset-sized distances, so they propagate. Re-run the inventory when a tool gains parameters: the helper's pattern catches names starting with MaxRisk, MaxLot, LotSize, Allowance or BeBuffer, and string names ending in Symbol, Symbols or Assets.

## Backups And Recovery

Apply writes a unique timestamped directory with original copies and a `receipt.json` under the workspace's `tmp/ecosystem-parameter-save/`. It creates that receipt before any destination write. If an apply is interrupted or the owner requests rollback, verify scope and use the receipt for the exact run:

```text
python -X utf8 <skill>/scripts/parameter_save.py --restore <receipt.json>
```

Restore first verifies all changed destination and backup hashes and refuses if later edits would be overwritten. It restores overwritten files byte for byte and removes files created by that run only if they still match the recorded output. Restore can be rerun after a partial apply or partial restore. Coordinate the same one-editor window for apply and restore.
