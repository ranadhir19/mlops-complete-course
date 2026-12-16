"""Tests for Capstone 3: the starter's three planted faults are
pinned, and the reference operation of the month is verified —
detection, executed retraining, honest audit pack, reviews."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REF = ROOT / "reference_solution"
STARTER = ROOT / "starter"
sys.path.insert(0, str(REF))
sys.path.insert(0, str(STARTER))

import monitor as starter_monitor          # noqa: E402
import retraining as starter_retraining    # noqa: E402
import audit as starter_audit              # noqa: E402
from month_run import operate_month, incident_reviews  # noqa: E402


def main():
    failures = []

    def check(name, cond, detail=""):
        print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")
        if not cond:
            failures.append(name)

    # The starter's planted faults, pinned.
    check("starter fault 1: monitor silent on the month's real drift",
          starter_monitor.check_drift(0.15)["alert"] is False)
    claim = starter_retraining.retrain()
    check("starter fault 2: retraining claimed but not executed",
          claim["status"] == "retrained" and claim["executed"] is False
          and claim["record"] is None)
    pack = starter_audit.build_pack({"a": 1}, ["a", "b", "c"])
    check("starter fault 3: audit pack silent about missing items",
          pack == {"present": 1} and "missing" not in pack)

    result = operate_month()
    signals = [a["signal"] for a in result["alerts"]]
    check("reference monitoring detects the drift", "drift" in signals)
    check("reference monitoring detects the outage",
          "feed freshness" in signals)
    check("drift figures are the recorded TVD 0.15 / PSI 0.115",
          result["drift"]["tvd"] == 0.15 and result["drift"]["psi"] == 0.115)
    check("outage is 5,400 requests, 0.625 percent of the month's hours",
          result["outage"]["requests_on_stopped_feed"] == 5400
          and result["outage"]["pct_of_month_hours"] == 0.625)
    check("month volume 2,220,000 requests",
          result["volume"]["total_requests"] == 2220000
          and result["volume"]["spike_added_requests"] == 420000)
    check("illustrative cost $309.90 + $60.64 = $370.54",
          result["cost_illustrative"]["spike_added"] == 60.64
          and result["cost_illustrative"]["month_total"] == 370.54)

    rt = result["retraining"]
    check("retraining shown executing: trigger, run, comparison, decision",
          rt["training_run"]["executed"] is True
          and rt["trigger"]["overall_line"] == 3.16
          and rt["trigger"]["fresh_food_line"] == 4.03
          and rt["comparison"]["challenger_overall_mae"]
          < rt["comparison"]["champion_overall_mae"]
          and rt["decision"] in ("PROMOTE", "REJECT"), str(rt))
    check("audit pack states its count and names its missing items",
          result["audit_pack"]["present"] == 18
          and result["audit_pack"]["required"] == 20
          and sorted(result["audit_pack"]["missing"])
          == ["label_delay_report", "post_change_review"])
    reviews = incident_reviews(result)
    check("one post-incident review per injected event",
          sorted(reviews) == ["cost_spike", "drift", "outage"]
          and all("Gap exposed" in t for t in reviews.values()))

    if failures:
        print(f"TESTS: FAIL ({', '.join(failures)})")
        return 1
    print("TESTS: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
