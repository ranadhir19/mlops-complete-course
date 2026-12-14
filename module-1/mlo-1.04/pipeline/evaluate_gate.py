"""Evaluation gate: candidate vs champion on the same honest eval set.

Three checks: headline threshold, champion comparison within tolerance,
named slice minimums (expressed as maximum MAE per slice). Registers
the candidate ONLY on a full pass.
"""
import json, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from pipeline.train import predict
from pipeline.registry import register_candidate, load_registry

def mae(model, rows):
    errs = [abs(predict(model, r) - r["units_sold"]) for r in rows if r.get("units_sold") is not None]
    return round(sum(errs) / len(errs), 4) if errs else None

def evaluate(candidate, champion, eval_rows, gates):
    cfg = gates["evaluation"]
    cand_mae = mae(candidate, eval_rows)
    champ_mae = mae(champion, eval_rows) if champion else None
    slices = {
        "fresh_food": [r for r in eval_rows if r["family"] == "fresh"],
        "promo_weeks": [r for r in eval_rows if r.get("is_promo")],
    }
    slice_maes = {k: mae(candidate, v) for k, v in slices.items()}
    checks = []
    checks.append({"name": "headline_mae", "measured": cand_mae, "bound": cfg["headline_mae_max"],
                   "passed": cand_mae is not None and cand_mae <= cfg["headline_mae_max"]})
    if champ_mae is not None:
        bound = round(champ_mae + cfg["champion_tolerance"], 4)
        checks.append({"name": "champion_comparison", "measured": cand_mae, "bound": bound, "passed": cand_mae <= bound})
    for name, scfg in cfg["slices"].items():
        checks.append({"name": f"slice_{name}", "measured": slice_maes[name], "bound": scfg["mae_max"],
                       "passed": slice_maes[name] is not None and slice_maes[name] <= scfg["mae_max"]})
    report = {"passed": all(c["passed"] for c in checks), "checks": checks,
              "candidate_mae": cand_mae, "champion_mae": champ_mae, "slice_maes": slice_maes,
              "gates_version": gates.get("version")}
    return report

def run_gate(candidate, champion, eval_rows, gates, registry_path=None):
    report = evaluate(candidate, champion, eval_rows, gates)
    if report["passed"] and registry_path:
        register_candidate(registry_path, candidate, report)
    return report

if __name__ == "__main__":
    print("evaluate_gate: import and call run_gate(); see tests/test_pipeline.py")
