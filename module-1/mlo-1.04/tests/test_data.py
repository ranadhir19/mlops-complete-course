"""Data tests: schema/range/distribution against honest and degraded snapshots."""
import json, os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from pipeline.data_validation import load_snapshot, validate_snapshot

BASE = os.path.join(os.path.dirname(__file__), "..")
GATES = json.load(open(os.path.join(BASE, "pipeline", "gates.json")))

class DataTests(unittest.TestCase):
    def test_honest_snapshot_passes_all_kinds(self):
        rows = load_snapshot(os.path.join(BASE, "data", "honest_snapshot.json"))
        rep = validate_snapshot(rows, GATES)
        self.assertTrue(rep["passed"], [a for a in rep["assertions"] if not a["passed"]])
    def test_degraded_passes_schema_and_range_but_fails_distribution(self):
        rows = load_snapshot(os.path.join(BASE, "data", "degraded_snapshot.json"))
        rep = validate_snapshot(rows, GATES)
        self.assertFalse(rep["passed"])
        for kind in ("schema", "range"):
            bad = [a for a in rep["assertions"] if a["kind"] == kind and not a["passed"]]
            self.assertEqual(bad, [], f"{kind} should pass on degraded snapshot: {bad}")
        dist_bad = [a for a in rep["assertions"] if a["kind"] == "distribution" and not a["passed"]]
        self.assertTrue(dist_bad, "a distribution assertion must catch the thinned family")
        self.assertTrue(any("fresh" in a["name"] for a in dist_bad), dist_bad)

if __name__ == "__main__":
    unittest.main(verbosity=2)
