"""Pipeline tests: distribution halt, slice refusal, headline refusal, clean pass."""
import json, os, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from pipeline.run_pipeline import run_pipeline
from pipeline.evaluate_gate import evaluate
from pipeline.data_validation import load_snapshot
from pipeline.registry import load_registry, save_registry

BASE = os.path.join(os.path.dirname(__file__), "..")
GATES = json.load(open(os.path.join(BASE, "pipeline", "gates.json")))
CHAMPION = json.load(open(os.path.join(BASE, "data", "champion.json")))

def fresh_registry(tmp):
    path = os.path.join(tmp, "registry.json")
    save_registry(path, {"champion": "champion-v1", "champion_model": CHAMPION, "candidates": []})
    return path

class PipelineTests(unittest.TestCase):
    def test_degraded_halts_at_distribution_before_training(self):
        with tempfile.TemporaryDirectory() as tmp:
            reg = fresh_registry(tmp)
            out = os.path.join(tmp, "run")
            code = run_pipeline(os.path.join(BASE, "data", "degraded_snapshot.json"), registry_path=reg, out_dir=out)
            self.assertNotEqual(code, 0)
            rec = json.load(open(os.path.join(out, "run_record.json")))
            self.assertEqual(rec.get("halted_at"), "data_tests")
            stage_names = [s["name"] for s in rec["stages"]]
            self.assertNotIn("train", stage_names, "training must never run after a data halt")
            failed = rec["failed_assertions"]
            self.assertTrue(all(a["kind"] == "distribution" for a in failed), failed)
            self.assertEqual(load_registry(reg)["candidates"], [], "nothing may be registered")

    def test_slice_refusal_while_headline_passes(self):
        eval_rows = load_snapshot(os.path.join(BASE, "data", "eval_set.json"))
        weakened = {"kind": "per_family_mean",
                    "family_means": {"fresh": CHAMPION["family_means"]["fresh"] + 15.0,
                                     "dry": CHAMPION["family_means"]["dry"],
                                     "household": CHAMPION["family_means"]["household"]},
                    "promo_effect": 10.0, "seed": 1}
        rep = evaluate(weakened, CHAMPION, eval_rows, GATES)
        by_name = {c["name"]: c for c in rep["checks"]}
        self.assertTrue(by_name["headline_mae"]["passed"], rep)
        self.assertFalse(by_name["slice_fresh_food"]["passed"], rep)
        self.assertFalse(rep["passed"])

    def test_headline_refusal(self):
        eval_rows = load_snapshot(os.path.join(BASE, "data", "eval_set.json"))
        bad = {"kind": "per_family_mean", "family_means": {"fresh": 90.0, "dry": 90.0, "household": 90.0},
               "promo_effect": 10.0, "seed": 1}
        rep = evaluate(bad, CHAMPION, eval_rows, GATES)
        self.assertFalse(rep["passed"])
        self.assertFalse({c["name"]: c for c in rep["checks"]}["headline_mae"]["passed"])

    def test_clean_run_registers_exactly_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            reg = fresh_registry(tmp)
            out = os.path.join(tmp, "run")
            code = run_pipeline(os.path.join(BASE, "data", "honest_snapshot.json"), registry_path=reg, out_dir=out)
            self.assertEqual(code, 0)
            rec = json.load(open(os.path.join(out, "run_record.json")))
            self.assertEqual([s["name"] for s in rec["stages"]],
                             ["record", "code_tests", "data_tests", "train", "evaluation_gate"])
            cands = load_registry(reg)["candidates"]
            self.assertEqual(len(cands), 1)
            self.assertEqual(cands[0]["status"], "promotion-ready")
            self.assertTrue(cands[0]["gate_report"]["passed"])

if __name__ == "__main__":
    unittest.main(verbosity=2)
