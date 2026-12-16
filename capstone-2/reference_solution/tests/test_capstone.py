"""Capstone 2 reference tests: the cures, and the starter's faults
demonstrated as faults (so the exercise itself is verified)."""
import importlib.util
import sys
import unittest
from pathlib import Path

REF = Path(__file__).resolve().parent.parent
STARTER = REF.parent / "starter"
sys.path.insert(0, str(REF))

import canary  # noqa: E402
import compression  # noqa: E402
import service  # noqa: E402


def load_starter(name, filename):
    spec = importlib.util.spec_from_file_location(name, STARTER / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


starter_service = load_starter("starter_service", "service.py")
starter_compression = load_starter("starter_compression", "compression.py")
starter_monitor_mod = load_starter("starter_monitor", "monitor.py")

GOOD = {"store": "S1", "family": "fresh",
        "recent_units": [149, 152, 152, 155], "promotion_uplift": 5}


class CapstoneTests(unittest.TestCase):
    def test_reference_refuses_missing_uplift(self):
        bad = {k: v for k, v in GOOD.items() if k != "promotion_uplift"}
        status, payload = service.predict(bad)
        self.assertEqual(status, 400)
        self.assertEqual(payload["field"], "promotion_uplift")

    def test_reference_answers_good_request(self):
        status, payload = service.predict(GOOD)
        self.assertEqual(status, 200)
        self.assertEqual(payload["forecast"], 157.0)

    def test_starter_fault_1_present(self):
        bad = {k: v for k, v in GOOD.items() if k != "promotion_uplift"}
        status, _payload = starter_service.predict(bad)
        self.assertEqual(status, 200)  # silently defaulted: the fault

    def test_starter_fault_2_present(self):
        result = starter_compression.report()
        self.assertEqual(result["decision"], "ADOPT")
        self.assertNotIn("mae_fresh", result)  # the slice never computed

    def test_trap_variant_breaches_slice_line(self):
        report = compression.report()
        trap = [v for v in report["variants"] if "trap" in v["name"]][0]
        self.assertLessEqual(trap["mae_overall"], report["max_overall_mae"])
        self.assertGreater(trap["mae_fresh"], report["max_fresh_mae"])
        self.assertEqual(trap["decision"], "REJECT")

    def test_int8_variant_adopted_on_full_table(self):
        report = compression.report()
        variant = [v for v in report["variants"]
                   if v["name"].startswith("int8")][0]
        self.assertEqual(variant["decision"], "ADOPT")
        self.assertEqual(variant["mae_overall"], 2.75)
        self.assertEqual(variant["mae_fresh"], 3.5)

    def test_starter_fault_3_present(self):
        monitor = starter_monitor_mod.load_monitor()
        for _ in range(40):
            self.assertIsNone(monitor.observe(True))
        self.assertEqual(monitor.candidate_share_percent, 5)  # never withdrawn

    def test_reference_trigger_fires_and_restores_champion(self):
        result = canary.run_canary()
        self.assertIsNotNone(result["firing_record"])
        self.assertEqual(result["firing_record"]["observed_value"], 0.6)
        self.assertEqual(result["final_candidate_share_percent"], 0)
        self.assertEqual(result["after_rollback"], {"1.0.0": 100})


if __name__ == "__main__":
    unittest.main(verbosity=2)
