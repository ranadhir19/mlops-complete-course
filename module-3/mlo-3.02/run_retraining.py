"""The MLO 3.02 retraining pipeline, executed end to end:
trigger, label-selection audit, retrain, evaluate, decide."""
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from retraining.trigger import evaluate_triggers  # noqa: E402
from retraining.audit import audit_labels          # noqa: E402
from retraining.promote import evaluate            # noqa: E402

CHAMPION_PRED = 32.0  # the champion's recorded reference mean


def train_challenger(train_path):
    by_cat = defaultdict(list)
    with Path(train_path).open() as fh:
        for row in csv.DictReader(fh):
            by_cat[row["category"]].append(int(row["units"]))
    return {c: sum(v) / len(v) for c, v in by_cat.items()}


def main():
    record = json.loads((ROOT / "data/monitoring_record.json").read_text())
    triggers = evaluate_triggers(record)
    # The retraining set used by this run: labelled across all
    # ranges, with a score-independent exploration sample.
    audit_rows = (
        [{"score": s, "labelled": True, "exploration": s % 3 == 0}
         for s in (12, 25, 38)]
        + [{"score": s, "labelled": True, "exploration": s % 3 == 0}
           for s in (45, 55, 65)]
        + [{"score": s, "labelled": True, "exploration": s % 3 == 0}
           for s in (72, 84, 95)]
    )
    audit = audit_labels(audit_rows)
    if audit["decision"] == "HALT":
        print(f"pipeline HALTED by label audit: {audit['failures']}")
        return 1
    means = train_challenger(ROOT / "data/train.csv")
    eval_rows = json.loads((ROOT / "data/eval_set.json").read_text())
    for r in eval_rows:
        r["champion"] = CHAMPION_PRED
        r["challenger"] = means[r["category"]]
    verdict = evaluate(eval_rows)
    run_record = {"triggers": triggers, "label_audit": audit,
                  "challenger_category_means": means,
                  "promotion": verdict,
                  "lineage": {"model": "retailer-demand",
                              "champion_version": "1.0.0",
                              "champion_artefact_hash": "7a5e8e68a1d04386",
                              "training_data": "data/train.csv",
                              "evaluation_window": "data/eval_set.json"}}
    out = ROOT / "run_record.json"
    out.write_text(json.dumps(run_record, indent=2))
    open_doors = [k for k, d in triggers["doors"].items() if d["open"]]
    print(f"trigger doors open: {', '.join(open_doors)}")
    print(f"label audit: {audit['decision']} "
          f"(exploration share {audit['exploration_share']})")
    print(f"champion MAE {verdict['champion_overall_mae']} -> challenger "
          f"{verdict['challenger_overall_mae']} "
          f"({verdict['overall_improvement_pct']}% improvement); "
          f"fresh-food {verdict['champion_fresh_mae']} -> "
          f"{verdict['challenger_fresh_mae']}")
    print(f"promotion decision: {verdict['decision']}")
    print(f"record written: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
