"""Capstone 2 reference run: the three starter failures, cured and
demonstrated, in one continuous record.

1. Contract: the reference path refuses a request missing
   promotion_uplift, naming the field (the starter answered it).
2. Compression: the full report — the starter's trap variant passes
   the overall line its own report checks and breaches the
   fresh-food slice line it never computed, so it is rejected; the
   int8 variant is adopted on the full table.
3. Canary: the armed trigger fires on the candidate's real breach
   and traffic returns to the champion; the incident record is
   written to incident_record.json beside this file.

The load test and cost plan reuse the MLO 2.04 build, as the brief
permits; its recorded knee and budget alert are cited in the
solution README, not re-measured here.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import canary  # noqa: E402
import compression  # noqa: E402
import service  # noqa: E402


def main():
    record = {"service": service.predict(
        {"store": "S1", "family": "fresh",
         "recent_units": [149, 152, 152, 155]})}
    status, payload = record["service"]
    print(f"contract: missing promotion_uplift -> status {status}, "
          f"field {payload.get('field')}")
    assert status == 400 and payload["field"] == "promotion_uplift"

    report = compression.report()
    for variant in report["variants"]:
        print(f"compression: {variant['name']}: {variant['size_bytes']} "
              f"bytes, overall {variant['mae_overall']}, fresh "
              f"{variant['mae_fresh']} -> {variant['decision']}")
    trap = [v for v in report["variants"] if "trap" in v["name"]][0]
    assert trap["mae_overall"] <= report["max_overall_mae"]
    assert trap["mae_fresh"] > report["max_fresh_mae"]
    assert trap["decision"] == "REJECT"

    result = canary.run_canary()
    firing = result["firing_record"]
    assert firing is not None, "armed trigger did not fire"
    print(f"canary: TRIGGER FIRED — observed error rate "
          f"{firing['observed_value']} over {firing['window_requests']} "
          f"requests, ceiling {firing['threshold_ceiling']}; candidate "
          f"share now {result['final_candidate_share_percent']} percent; "
          f"after rollback {result['after_rollback']}")
    assert result["after_rollback"] == {"1.0.0": 100}
    incident = {"incident": "candidate 1.1.0 breached its error "
                            "ceiling during canary",
                **firing, "after_rollback": result["after_rollback"]}
    (HERE / "incident_record.json").write_text(
        json.dumps(incident, indent=2) + "\n")
    print("incident record written: incident_record.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
