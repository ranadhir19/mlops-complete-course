"""Tests for MLO 2.04: plan, knee rule, scaling rules, budget alerts."""
import json
import sys
import unittest
from pathlib import Path

TOPIC = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TOPIC))
sys.path.insert(0, str(TOPIC / "loadtest"))
sys.path.insert(0, str(TOPIC / "budget"))
sys.path.insert(0, str(TOPIC / "scaling"))

from check_budget import check  # noqa: E402
from evaluate_rules import evaluate  # noqa: E402
from knee import find_knee  # noqa: E402
from serving.service import verify_hash  # noqa: E402


def step(concurrency, p95, rps):
    return {"concurrency": concurrency, "p95_ms": p95,
            "throughput_rps": rps}


class ScalingBudgetTests(unittest.TestCase):
    def test_plan_steps_increasing_and_mix_sums_to_100(self):
        plan = json.loads((TOPIC / "loadtest" / "plan.json").read_text())
        steps = plan["steps_concurrency"]
        self.assertTrue(all(b > a for a, b in zip(steps, steps[1:])))
        mix = plan["request_mix"]
        self.assertAlmostEqual(mix["fresh_share"] + mix["pantry_share"], 1.0)

    def test_knee_rule_marks_steep_step(self):
        steps = [step(1, 10, 50), step(2, 12, 90), step(4, 15, 130),
                 step(8, 60, 140), step(16, 200, 145)]
        knee = find_knee(steps)
        self.assertIsNotNone(knee)
        self.assertEqual(knee["concurrency"], 8)

    def test_knee_rule_marks_none_on_gentle_table(self):
        steps = [step(1, 10, 50), step(2, 11, 95), step(4, 12, 180),
                 step(8, 13, 340)]
        self.assertIsNone(find_knee(steps))

    def test_add_fires_above_line_remove_not_inside_window(self):
        rules = json.loads((TOPIC / "scaling" / "rules.json").read_text())
        surge = [0.9 * 100] * 12
        events = evaluate(rules, 100.0, surge)
        self.assertTrue(any(e["event"] == "add_replica" for e in events))
        short = [0.9 * 100] * 3
        self.assertEqual(evaluate(rules, 100.0, short), [])

    def test_budget_alert_names_line_threshold_owner(self):
        budget = json.loads((TOPIC / "budget" / "budget.json").read_text())
        alerts = check(budget, 309.90)
        self.assertEqual(len(alerts), 1)
        self.assertEqual(alerts[0]["threshold_usd"], 280.0)
        self.assertIn("80 percent", alerts[0]["line"])
        self.assertTrue(alerts[0]["owner"])
        self.assertEqual(check(budget, 100.0), [])

    def test_illustrative_month_sums_to_309_90(self):
        budget = json.loads((TOPIC / "budget" / "budget.json").read_text())
        total = round(sum(budget["illustrative_month_lines_usd"].values()), 2)
        self.assertEqual(total, 309.90)

    def test_hash_verifies_before_load(self):
        self.assertEqual(verify_hash(), "7a5e8e68a1d04386")


if __name__ == "__main__":
    unittest.main(verbosity=2)
