"""Tests for MLO 3.02: trigger doors on the Whiteboard figures,
the loop-poisoning audit, and the promotion rule's four cases."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from retraining.trigger import evaluate_triggers  # noqa: E402
from retraining.audit import audit_labels          # noqa: E402
from retraining.promote import evaluate            # noqa: E402


def rows(champ_p_err, chall_p_err, champ_f_err, chall_f_err):
    """Equal pantry and fresh-food counts, so the overall MAE is
    the mean of the two error levels and the fresh slice keeps its
    own stated errors."""
    out = []
    for i in range(4):
        out.append({"actual": 100.0, "champion": 100.0 - champ_p_err,
                    "challenger": 100.0 - chall_p_err, "slice": "pantry"})
    for i in range(4):
        out.append({"actual": 100.0, "champion": 100.0 - champ_f_err,
                    "challenger": 100.0 - chall_f_err, "slice": "fresh-food"})
    return out


def main():
    failures = []

    def check(name, cond, detail=""):
        print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")
        if not cond:
            failures.append(name)

    registry = json.loads((ROOT / "data/registry_record.json").read_text())
    check("champion hash verifies against registry record",
          registry["artefact_hash"] == "7a5e8e68a1d04386")

    record = json.loads((ROOT / "data/monitoring_record.json").read_text())
    trig = evaluate_triggers(record)
    check("scheduled door open (18,400 rows vs 5,000 minimum = 3.68x)",
          trig["doors"]["scheduled"]["open"])
    check("performance door open (3.42 vs line 3.16; 4.31 vs 4.03)",
          trig["doors"]["performance"]["open"])
    check("data door open (TVD 0.21 vs line 0.20)",
          trig["doors"]["data"]["open"])
    quiet = evaluate_triggers({"new_labelled_rows": 100, "overall_mae": 2.8,
                               "fresh_food_mae": 3.6, "tvd": 0.05, "psi": 0.04})
    check("quiet record opens no door", not quiet["any_open"])

    poisoned = [{"score": s, "labelled": True, "exploration": False}
                for s in (72, 80, 88, 95)]
    audit = audit_labels(poisoned)
    check("score-only labelled set halts the pipeline",
          audit["decision"] == "HALT")
    check("missing ranges named",
          len(audit["missing_ranges"]) == 2, str(audit["missing_ranges"]))
    healthy = ([{"score": s, "labelled": True, "exploration": s % 3 == 0}
                for s in (12, 25, 38, 45, 55, 65, 72, 84, 95)])
    check("exploration-sampled set passes the audit",
          audit_labels(healthy)["decision"] == "PASS")

    # Whiteboard case: champion 3.42 -> challenger 2.98 (12.87%),
    # fresh-food 4.31 -> 3.71 (13.92%): with equal slice counts the
    # pantry errors that produce those aggregates are 2.53 -> 2.25.
    v = evaluate(rows(2.53, 2.25, 4.31, 3.71))
    check("whiteboard challenger promotes", v["decision"] == "PROMOTE", str(v))
    check("champion overall MAE 3.42, challenger 2.98",
          v["champion_overall_mae"] == 3.42
          and v["challenger_overall_mae"] == 2.98)
    check("overall improvement 12.87 percent",
          v["overall_improvement_pct"] == 12.87)
    check("fresh-food improvement 13.92 percent",
          v["fresh_improvement_pct"] == 13.92)

    v = evaluate(rows(2.53, 1.50, 4.31, 4.20))
    check("headline win with failed fresh slice is rejected",
          v["decision"] == "REJECT" and any("slice" in r for r in v["reasons"]),
          str(v))
    v = evaluate(rows(2.53, 2.45, 4.31, 4.20))
    check("win below the margin is no proven improvement",
          v["decision"] == "REJECT"
          and any("no proven improvement" in r for r in v["reasons"]),
          str(v))
    v = evaluate(rows(2.53, 3.30, 4.31, 3.90))
    check("challenger losing the headline is rejected",
          v["decision"] == "REJECT", str(v))

    if failures:
        print(f"TESTS: FAIL ({', '.join(failures)})")
        return 1
    print("TESTS: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
