"""Tests for MLO 2.03: configuration, contract, trigger, rollback."""
import json
import sys
import unittest
from pathlib import Path

TOPIC = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TOPIC / "deploy"))
sys.path.insert(0, str(TOPIC / "deploy" / "local"))

from router import Router  # noqa: E402
from service import (CANDIDATE_PARAMETERS, CHAMPION_PARAMETERS,  # noqa: E402
                     ServiceInstance, verify_hashes)
from trigger import RollbackTrigger  # noqa: E402

GOOD = {"store": "S1", "family": "fresh",
        "recent_units": [149, 152, 152, 155], "promotion_uplift": 5}


class DeploymentTests(unittest.TestCase):
    def test_staircase_shares_valid(self):
        config = json.loads((TOPIC / "deploy" / "canary.json").read_text())
        shares = config["staircase_shares_percent"]
        self.assertEqual(shares, sorted(shares))
        self.assertTrue(all(0 <= s <= 100 for s in shares))
        self.assertEqual(shares[-1], 100)
        self.assertEqual(config["starting_candidate_share_percent"], shares[0])

    def test_hashes_verify_before_any_split(self):
        hashes = verify_hashes()
        self.assertEqual(hashes["1.0.0"], "7a5e8e68a1d04386")

    def test_either_version_answers_with_contract_fields(self):
        for version, params in (("1.0.0", CHAMPION_PARAMETERS),
                                ("1.1.0", CANDIDATE_PARAMETERS)):
            status, payload = ServiceInstance(version, params).handle(GOOD)
            self.assertEqual(status, 200)
            self.assertEqual(payload["model_version"], version)
            self.assertIn("forecast", payload)

    def test_malformed_refused_by_both_versions(self):
        for version, params in (("1.0.0", CHAMPION_PARAMETERS),
                                ("1.1.0", CANDIDATE_PARAMETERS)):
            status, payload = ServiceInstance(version, params).handle(
                {"store": "S1"})
            self.assertEqual(status, 400)
            self.assertEqual(payload["field"], "family")

    def test_trigger_fires_on_breach_not_below_ceiling(self):
        trigger = RollbackTrigger(20, 0.1, "1.1.0")
        for _ in range(19):
            self.assertIsNone(trigger.observe(True))
        firing = trigger.observe(True)
        self.assertIsNotNone(firing)
        self.assertEqual(firing["observed_value"], 1.0)
        calm = RollbackTrigger(20, 0.1, "1.1.0")
        for _ in range(20):
            self.assertIsNone(calm.observe(False))

    def test_after_firing_all_traffic_to_champion(self):
        champion = ServiceInstance("1.0.0", CHAMPION_PARAMETERS)
        candidate = ServiceInstance("1.1.0", CANDIDATE_PARAMETERS,
                                    fault_on=True)
        trigger = RollbackTrigger(20, 0.1, "1.1.0")
        router = Router(champion, candidate, 5, trigger)
        requests = [GOOD,
                    {"store": "S1", "family": "pantry",
                     "recent_units": [135, 137, 136, 138],
                     "promotion_uplift": 0}]
        for i in range(1000):
            router.route(requests[i % 2])
            if router.firing_record is not None:
                break
        self.assertIsNotNone(router.firing_record)
        self.assertEqual(router.candidate_share_percent, 0)
        for i in range(50):
            status, payload = router.route(requests[i % 2])
            self.assertEqual(status, 200)
            self.assertEqual(payload["model_version"], "1.0.0")


if __name__ == "__main__":
    unittest.main(verbosity=2)
