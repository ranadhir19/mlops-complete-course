"""Code tests: unit (incl. promotion-week case), integration, contract."""
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from pipeline.transforms import transform_row, transform_rows, is_promotion_week
from pipeline.data_validation import validate_snapshot
import json

FIXTURE = [
    {"family": "fresh", "week": 10, "is_promo": 0, "basket_size": 20.0, "units_sold": 51.0},
    {"family": "dry", "week": 11, "is_promo": 1, "basket_size": 15.0, "units_sold": 41.0},
    {"family": "household", "week": 12, "is_promo": 0, "basket_size": None, "units_sold": 19.0},
]

def run_all():
    suite = unittest.TestLoader().loadTestsFromTestCase(CodeTests)
    result = unittest.TextTestRunner(verbosity=0).run(suite)
    return result.wasSuccessful(), f"{result.testsRun} code tests, failures={len(result.failures)}, errors={len(result.errors)}"

class CodeTests(unittest.TestCase):
    def test_unit_transform_basic(self):
        out = transform_row(FIXTURE[0])
        self.assertEqual(out["family"], "fresh")
        self.assertEqual(out["basket_size"], 20.0)
    def test_unit_empty_field(self):
        out = transform_row(FIXTURE[2])
        self.assertEqual(out["basket_size"], 0.0)
    def test_promotion_week_case(self):
        # The meaning-changing tidy-up from the pack, pinned:
        self.assertTrue(is_promotion_week(10, promo_weeks={10, 20}))
        self.assertFalse(is_promotion_week(11, promo_weeks={10, 20}))
        out = transform_row({"family": "dry", "week": 10, "is_promo": 0, "basket_size": 5, "units_sold": 30}, promo_weeks={10})
        self.assertEqual(out["is_promo"], 1)
    def test_integration_ingest_to_features(self):
        feats = transform_rows(FIXTURE)
        self.assertEqual(len(feats), 3)
        gates = json.load(open(os.path.join(os.path.dirname(__file__), "..", "pipeline", "gates.json")))
        # fixture rows themselves satisfy schema/range kinds (distribution is snapshot-level)
        rep = validate_snapshot(FIXTURE * 40, gates)
        schema_range = [a for a in rep["assertions"] if a["kind"] in ("schema", "range")]
        self.assertTrue(all(a["passed"] for a in schema_range), schema_range)
    def test_contract_output_shape(self):
        out = transform_row(FIXTURE[1])
        self.assertEqual(set(out.keys()), {"family", "is_promo", "basket_size", "basket_log", "units_sold"})
        self.assertIsInstance(out["basket_size"], float)
        self.assertIn(out["is_promo"], (0, 1))

if __name__ == "__main__":
    unittest.main(verbosity=2)
