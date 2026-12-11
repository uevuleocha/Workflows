"""Tests for parameter_save.py. Set PARAMETER_SAVE_TEST_DIR to keep fixtures in a chosen folder."""

import json
import os
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import parameter_save as ps  # noqa: E402

BOT = """
using cAlgo.API;
public class Fixture : Robot
{
    [Parameter("Is Synthetic Asset", DefaultValue = true)]
    public bool IsSynthetic { get; set; }
    [Parameter("Is Crypto", DefaultValue = false)]
    public bool IsCrypto { get; set; }
    [Parameter("Asset Class", DefaultValue = "AUTO")]
    public string TS_AssetClassName { get; set; }
    [Parameter("Max Risk Pips", DefaultValue = 0.0)]
    public double MaxRiskPips { get; set; }
    [Parameter("Allowance Pips", DefaultValue = -1.0)]
    public double AllowancePips { get; set; }
    [Parameter("Daily Allowance %", DefaultValue = 1.0)]
    public double DailyAllowancePct { get; set; }
    [Parameter("Bullish Webhook", DefaultValue = "")]
    public string BullishWebhookUrl { get; set; }
    [Parameter("Bearish Webhook", DefaultValue = "")]
    public string BearHook { get; set; }
    [Parameter("Bullish Server Role ID", DefaultValue = "<@&ID>")]
    public string BullishServerRoleID { get; set; }
    [Parameter("Notes", DefaultValue = "")]
    public string Notes { get; set; }
    [Parameter("Lookback", DefaultValue = 20)]
    public int Lookback { get; set; }
    [Parameter("Data Directory", DefaultValue = "C:/data")]
    public string DataDirectory { get; set; }
    [Parameter("Enable 24/7 Engine", DefaultValue = false)]
    public bool Enable_24_7_Engine { get; set; }
    [Parameter("Enable 24/5 Engine", DefaultValue = false)]
    public bool Enable_24_5_Engine { get; set; }
    [Parameter("DEBUGGING", DefaultValue = false)]
    public bool DEBUGGING { get; set; }
}
"""

SLOTS = """
using cAlgo.API;
public class Slots : Robot
{
    [Parameter("Asset Class Name")]
    public string AssetClassName { get; set; }
    [Parameter("Is Synthetic", DefaultValue = "")]
    public string IsSynthetic { get; set; }
    [Parameter("Bullish Server Role ID", DefaultValue = "<@&ID>")]
    public string BullishRoleID { get; set; }
    [Parameter("Asset 1 Symbol", DefaultValue = "")]
    public string Asset1_Symbol { get; set; }
    [Parameter("Is Crypto Asset?", DefaultValue = false)]
    public bool Asset1_IsCrypto { get; set; }
    [Parameter("Bullish Webhook", DefaultValue = "")]
    public string Asset1_BullWebhook { get; set; }
    [Parameter("Asset 2 Symbol", DefaultValue = "")]
    public string Asset2_Symbol { get; set; }
    [Parameter("Is Crypto Asset?", DefaultValue = false)]
    public bool Asset2_IsCrypto { get; set; }
    [Parameter("Bullish Webhook", DefaultValue = "")]
    public string Asset2_BullWebhook { get; set; }
}
"""

GOLD = {"path": "Fixture Bot/METALZ/GOLD.cbotset", "class": "METALZ", "symbol": "XAUUSD",
        "period": "h1", "schedule": "24/5", "synthetic": False}
STEP = {"path": "Fixture Bot/SYNTHETICS/STEP 500.cbotset", "class": "SYNTHETICS",
        "symbol": "Step Index 500", "period": "m1", "schedule": "24/7", "synthetic": True}


def save(path, doc):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(ps.encode(doc, bom=True))


def load(path):
    return ps.decode(path.read_bytes())


class ParameterSaveTests(unittest.TestCase):
    def setUp(self):
        base = os.environ.get("PARAMETER_SAVE_TEST_DIR")
        if base:
            Path(base).mkdir(parents=True, exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(dir=base)
        self.base = Path(self.temp.name)
        self.workspace = self.base / "workspace"
        (self.workspace / "tmp").mkdir(parents=True)
        self.root = self.base / "Parameters"
        self.root.mkdir()
        self.bot = self.base / "Fixture Bot.cs"
        self.bot.write_text(BOT, encoding="utf-8")
        self.slots = self.base / "Slots Bot.cs"
        self.slots.write_text(SLOTS, encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def manifest(self, mode, targets, requested, tool="Fixture Bot", source=None, **extra):
        spec = {"workspace": str(self.workspace), "root": str(self.root), "tool": tool,
                "scope": "asset", "mode": mode, "source": str(source or self.bot),
                "requested": requested, "targets": targets, **extra}
        path = self.base / f"manifest-{len(list(self.base.glob('manifest-*')))}.json"
        path.write_text(json.dumps(spec), encoding="utf-8")
        return path

    def plan(self, manifest):
        return ps.make_plan(manifest.read_bytes())

    def apply(self, manifest):
        plan = self.plan(manifest)
        return plan, ps.apply_plan(manifest, plan, plan[3]["preview_id"])

    def reset_gold(self):
        manifest = self.manifest("reset", [GOLD], ["XAUUSD"])
        return self.apply(manifest)

    def example(self, **changes):
        self.reset_gold()
        gold = self.root / GOLD["path"]
        doc = load(gold)
        doc["Parameters"].update({"BullishWebhookUrl": "https://example.invalid/gold-bull",
                                  "BearHook": "https://example.invalid/gold-bear",
                                  "BullishServerRoleID": "<@&123>", "Notes": "owner text",
                                  "Lookback": 34, "MaxRiskPips": 500.0, "AllowancePips": 250.0,
                                  **changes})
        save(gold, doc)
        return doc

    def test_reset_overwrites_with_backup_and_code_defaults(self):
        gold = self.root / GOLD["path"]
        save(gold, {"Chart": {"Symbol": "XAUUSD", "Period": "h1"},
                    "Parameters": {"Notes": "stale", "Lookback": 5}})
        original = gold.read_bytes()
        plan, receipt = self.reset_gold()
        params = load(gold)["Parameters"]
        self.assertEqual(plan[3]["targets"][0]["action"], "update")
        self.assertEqual((receipt.parent / "originals" / GOLD["path"]).read_bytes(), original)
        self.assertTrue(gold.read_bytes().startswith(b"\xef\xbb\xbf"))
        self.assertEqual(params["Notes"], "")
        self.assertEqual(params["Lookback"], 20)
        self.assertEqual(params["DataDirectory"], "")
        self.assertEqual(params["BullishServerRoleID"], "<@&ID>")
        self.assertEqual((params["MaxRiskPips"], params["AllowancePips"]), (0.0, -1.0))
        self.assertEqual((params["IsCrypto"], params["IsSynthetic"]), (False, False))
        self.assertEqual(params["TS_AssetClassName"], "METALZ")
        self.assertEqual((params["Enable_24_5_Engine"], params["Enable_24_7_Engine"]), (True, False))
        identity = plan[3]["targets"][0]["identity"]
        self.assertEqual(identity["Chart.Symbol"], "XAUUSD")
        self.assertIn("IsCrypto", identity)
        self.assertEqual(plan[3]["targets"][0]["webhooks"]["BearHook"], "code default")

    def test_reset_takes_one_asset_and_no_overrides(self):
        with self.assertRaisesRegex(ValueError, "one named asset"):
            self.plan(self.manifest("reset", [GOLD, STEP], ["XAUUSD", "Step Index 500"]))
        with self.assertRaisesRegex(ValueError, "no overrides"):
            self.plan(self.manifest("reset", [GOLD | {"overrides": {"Lookback": 9}}], ["XAUUSD"]))

    def test_propagate_blanks_webhooks_and_keeps_role_ids(self):
        self.example()
        manifest = self.manifest("propagate", [STEP], ["Step Index 500"], model=GOLD["path"])
        plan, _ = self.apply(manifest)
        params = load(self.root / STEP["path"])["Parameters"]
        report = plan[3]["targets"][0]
        self.assertEqual((params["BullishWebhookUrl"], params["BearHook"]), ("", ""))
        self.assertEqual(report["webhooks"]["BearHook"], "blank (webhook rule)")
        self.assertEqual(params["BullishServerRoleID"], "<@&123>")
        self.assertEqual(report["role_ids"], ["BullishServerRoleID"])
        self.assertEqual((params["Notes"], params["Lookback"]), ("owner text", 34))

    def test_propagate_keeps_target_own_webhook(self):
        self.example()
        step = self.root / STEP["path"]
        save(step, {"Chart": {"Symbol": "Step Index 500", "Period": "m1"},
                    "Parameters": {"BullishWebhookUrl": "https://example.invalid/step-bull"}})
        plan, _ = self.apply(self.manifest("propagate", [STEP], ["Step Index 500"], model=GOLD["path"]))
        params = load(step)["Parameters"]
        self.assertEqual(params["BullishWebhookUrl"], "https://example.invalid/step-bull")
        self.assertEqual(params["BearHook"], "")
        self.assertEqual(plan[3]["targets"][0]["webhooks"]["BullishWebhookUrl"], "kept")
        with self.assertRaisesRegex(ValueError, "webhook"):
            self.plan(self.manifest("propagate", [STEP | {"overrides": {"BearHook": "x"}}],
                                    ["Step Index 500"], model=GOLD["path"]))

    def test_flags_come_from_context_not_example(self):
        self.example()
        self.apply(self.manifest("propagate", [STEP], ["Step Index 500"], model=GOLD["path"]))
        params = load(self.root / STEP["path"])["Parameters"]
        self.assertEqual((params["IsCrypto"], params["IsSynthetic"]), (True, True))
        self.assertEqual(params["TS_AssetClassName"], "SYNTHETICS")
        self.assertEqual((params["Enable_24_5_Engine"], params["Enable_24_7_Engine"]), (False, True))

    def test_per_asset_numbers_not_copied(self):
        self.example()
        plan, _ = self.apply(self.manifest("propagate", [STEP], ["Step Index 500"], model=GOLD["path"]))
        params = load(self.root / STEP["path"])["Parameters"]
        self.assertEqual((params["MaxRiskPips"], params["AllowancePips"]), (0.0, -1.0))
        self.assertEqual(params["DailyAllowancePct"], 1.0)
        self.assertEqual(plan[3]["targets"][0]["per_asset"]["MaxRiskPips"], "code default (not copied)")
        given = STEP | {"asset_values": {"MaxRiskPips": 200.0, "AllowancePips": 100.0}}
        plan, _ = self.apply(self.manifest("propagate", [given], ["Step Index 500"], model=GOLD["path"]))
        params = load(self.root / STEP["path"])["Parameters"]
        self.assertEqual((params["MaxRiskPips"], params["AllowancePips"]), (200.0, 100.0))
        with self.assertRaisesRegex(ValueError, "not per-asset"):
            self.plan(self.manifest("propagate", [STEP | {"asset_values": {"Lookback": 3}}],
                                    ["Step Index 500"], model=GOLD["path"]))

    def test_unnamed_target_and_all_refused(self):
        self.example()
        with self.assertRaisesRegex(ValueError, "not named by the owner"):
            self.plan(self.manifest("propagate", [STEP], ["Step Index 3000"], model=GOLD["path"]))
        with self.assertRaisesRegex(ValueError, "explicit list"):
            self.plan(self.manifest("propagate", [STEP], ["all"], model=GOLD["path"]))
        preview = self.plan(self.manifest("propagate", [STEP], ["Step Index 500", "BTCUSD"],
                                          model=GOLD["path"]))[3]
        self.assertEqual(preview["not_targeted"], ["BTCUSD"])

    def test_unknown_asset_stops(self):
        self.example()
        unknown = {key: value for key, value in STEP.items() if key != "schedule"}
        with self.assertRaisesRegex(ValueError, "schedule"):
            self.plan(self.manifest("propagate", [unknown], ["Step Index 500"], model=GOLD["path"]))
        with self.assertRaisesRegex(ValueError, "conflicts"):
            self.plan(self.manifest("propagate", [STEP | {"synthetic": False}], ["Step Index 500"],
                                    model=GOLD["path"]))
        with self.assertRaisesRegex(ValueError, "broker symbol"):
            self.plan(self.manifest("propagate", [{k: v for k, v in STEP.items() if k != "symbol"}],
                                    ["Step Index 500"], model=GOLD["path"]))

    def test_class_save_without_symbol_stops(self):
        target = {"path": "Fixture Bot/METALZ.cbotset", "class": "METALZ", "period": "D1",
                  "schedule": "24/5", "synthetic": False}
        manifest = self.manifest("reset", [target], ["METALZ"], scope="class")
        with self.assertRaisesRegex(ValueError, "no class anchors"):
            self.plan(manifest)
        save(self.root / target["path"], {"Chart": {"Symbol": "XAUUSD", "Period": "D1"}, "Parameters": {}})
        self.assertEqual(self.plan(manifest)[3]["targets"][0]["symbol"], "XAUUSD")

    def test_mixed_schedule_only_for_general_class_saves(self):
        target = {"path": "Fixture Bot/GENERAL.cbotset", "class": "GENERAL", "symbol": "Step Index 500",
                  "period": "h1", "schedule": "mixed", "synthetic": False}
        with self.assertRaisesRegex(ValueError, "not mixed"):
            self.plan(self.manifest("reset", [target], ["GENERAL"], scope="class"))
        with self.assertRaisesRegex(ValueError, "schedule"):
            self.plan(self.manifest("reset", [GOLD | {"schedule": "mixed"}], ["XAUUSD"]))

    def test_prefixed_slot_flags_set_from_stated_slots(self):
        model = {"path": "Slots Bot/SYNTHETICS.cbotset", "class": "SYNTHETICS", "symbol": "Step Index 500",
                 "period": "D1", "schedule": "24/7", "synthetic": True,
                 "slots": {"1": {"symbol": "Step Index 500", "schedule": "24/7", "synthetic": True},
                           "2": {"symbol": "Volatility 20 (1s) Index", "schedule": "24/7",
                                 "synthetic": True}}}
        self.apply(self.manifest("reset", [model], ["SYNTHETICS"], tool="Slots Bot",
                                 source=self.slots, scope="class"))
        path = self.root / model["path"]
        doc = load(path)
        doc["Parameters"].update({"Asset1_BullWebhook": "https://example.invalid/s1",
                                  "BullishRoleID": "<@&9>"})
        save(path, doc)
        metals = {"path": "Slots Bot/METALZ.cbotset", "class": "METALZ", "symbol": "XAUUSD",
                  "period": "D1", "schedule": "24/5", "synthetic": False}
        manifest = self.manifest("propagate", [metals], ["METALZ"], tool="Slots Bot", source=self.slots,
                                 scope="class", model=model["path"])
        with self.assertRaisesRegex(ValueError, "slots are never copied"):
            self.plan(manifest)
        metals["slots"] = {"1": {"symbol": "XAUUSD", "schedule": "24/5", "synthetic": False}}
        self.apply(self.manifest("propagate", [metals], ["METALZ"], tool="Slots Bot", source=self.slots,
                                 scope="class", model=model["path"]))
        params = load(self.root / metals["path"])["Parameters"]
        self.assertEqual((params["Asset1_Symbol"], params["Asset1_IsCrypto"]), ("XAUUSD", False))
        self.assertEqual((params["Asset2_Symbol"], params["Asset2_IsCrypto"]), ("", False))
        self.assertEqual(params["IsSynthetic"], "")
        self.assertEqual(params["Asset1_BullWebhook"], "")
        self.assertEqual(params["BullishRoleID"], "<@&9>")
        self.assertEqual(load(path)["Parameters"]["IsSynthetic"], "1, 2")

    def test_restore_returns_original(self):
        gold = self.root / GOLD["path"]
        save(gold, {"Chart": {"Symbol": "XAUUSD", "Period": "h1"}, "Parameters": {"Notes": "old"}})
        original = gold.read_bytes()
        _, receipt = self.reset_gold()
        self.assertNotEqual(gold.read_bytes(), original)
        ps.restore(receipt)
        self.assertEqual(gold.read_bytes(), original)


if __name__ == "__main__":
    unittest.main()
