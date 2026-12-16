"""The MLO 2.03 local-equivalent canary run, end to end.

Phase 1 (healthy): the candidate serves its 5 percent design share
with no fault; the trigger watches and does not fire.
Phase 2 (breach): the candidate's fault is switched on and real
traffic is driven through the router until the candidate's error
rate over the configured window breaches the configured ceiling;
the trigger fires and rewrites the candidate share to zero.
Phase 3 (after): further traffic is served entirely by the champion.

The run writes its record to run_record.json beside this file. The
Azure run expresses the same configuration on a managed endpoint;
deploy/azure/README.md maps the steps one to one.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOPIC = HERE.parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(TOPIC / "deploy"))

from router import Router  # noqa: E402
from service import (CANDIDATE_PARAMETERS, CHAMPION_PARAMETERS,  # noqa: E402
                     ServiceInstance, verify_hashes)
from trigger import RollbackTrigger  # noqa: E402


def load_requests():
    eval_set = json.loads((TOPIC / "data" / "eval_set.json").read_text())
    return [{k: rec[k] for k in ("store", "family", "recent_units",
                                 "promotion_uplift")}
            for rec in eval_set["records"]]


def drive(router, requests, count):
    versions, errors = {}, 0
    for i in range(count):
        status, payload = router.route(requests[i % len(requests)])
        if status >= 500:
            errors += 1
        else:
            versions[payload["model_version"]] = \
                versions.get(payload["model_version"], 0) + 1
    return versions, errors


def main():
    config = json.loads((TOPIC / "deploy" / "canary.json").read_text())
    hashes = verify_hashes()
    print(f"artefact hashes verified against the registry records: {hashes}")
    share = config["starting_candidate_share_percent"]
    trig_cfg = config["rollback_trigger"]
    requests = load_requests()
    record = {"config": config, "phases": []}

    champion = ServiceInstance("1.0.0", CHAMPION_PARAMETERS)
    candidate = ServiceInstance("1.1.0", CANDIDATE_PARAMETERS, fault_on=False)
    trigger = RollbackTrigger(trig_cfg["window_requests"], trig_cfg["ceiling"],
                              "1.1.0")
    router = Router(champion, candidate, share, trigger)
    versions, errors = drive(router, requests, 200)
    print(f"phase 1 healthy: answered by {versions}, errors {errors}, "
          f"trigger fired: {router.firing_record is not None}")
    record["phases"].append({"phase": "healthy", "answered_by": versions,
                             "errors": errors,
                             "trigger_fired": router.firing_record is not None})
    assert router.firing_record is None and errors == 0

    candidate.fault_on = True
    versions, errors = drive(router, requests, 1000)
    firing = router.firing_record
    print(f"phase 2 breach: answered by {versions}, errors {errors}")
    assert firing is not None, "trigger did not fire on a breached ceiling"
    print(f"TRIGGER FIRED: observed candidate error rate "
          f"{firing['observed_value']} over a {firing['window_requests']}-request "
          f"window, ceiling {firing['threshold_ceiling']}; version "
          f"{firing['version_withdrawn']} withdrawn; candidate share now "
          f"{router.candidate_share_percent} percent")
    record["phases"].append({"phase": "breach", "answered_by": versions,
                             "errors": errors, "firing_record": firing})

    versions, errors = drive(router, requests, 100)
    print(f"phase 3 after rollback: answered by {versions}, errors {errors}")
    assert versions == {"1.0.0": 100} and errors == 0
    record["phases"].append({"phase": "after_rollback",
                             "answered_by": versions, "errors": errors})
    record["firing_record"] = firing
    out = HERE / "run_record.json"
    out.write_text(json.dumps(record, indent=2) + "\n")
    print(f"run record written: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
