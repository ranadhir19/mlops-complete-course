"""Capstone 2 reference canary: the trigger, armed, firing for real.

Candidate 1.1.0 (window-three variant) serves a 5 percent share
behind a deterministic router. Its injected fault errors on every
fresh-food request. The rollback trigger is ARMED: when the
candidate's error rate over the 20-request window breaches the
0.10 ceiling, the share is rewritten to zero, a firing record is
produced, and all later traffic is answered by champion 1.0.0.
"""
import json
from collections import deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHAMPION = [0.25, 0.25, 0.25, 0.25, 1.0]
CANDIDATE = [1 / 3, 1 / 3, 1 / 3, 0.0, 1.0]
WINDOW = 20
CEILING = 0.10
SHARE = 5


def serve(parameters, version, record, fault_on=False):
    if fault_on and record["family"] == "fresh":
        return 500, {"error": "candidate instance fault (injected)"}
    forecast = sum(w * u for w, u in zip(parameters[:4],
                                         record["recent_units"]))
    forecast += parameters[4] * record["promotion_uplift"]
    return 200, {"forecast": round(forecast, 2),
                 "model_name": "retailer-demand",
                 "model_version": version}


def run_canary():
    eval_set = json.loads((HERE / "eval_set.json").read_text())
    requests = [{k: rec[k] for k in ("store", "family", "recent_units",
                                     "promotion_uplift")}
                for rec in eval_set["records"]]
    window = deque(maxlen=WINDOW)
    share = SHARE
    firing = None
    answered = {}
    errors = 0
    for i in range(1000):
        record = requests[i % len(requests)]
        if share > 0 and i % 100 < share:
            status, payload = serve(CANDIDATE, "1.1.0", record,
                                    fault_on=True)
            if status >= 500:
                errors += 1
            else:
                answered["1.1.0"] = answered.get("1.1.0", 0) + 1
            window.append(1 if status >= 500 else 0)
            if firing is None and len(window) == WINDOW:
                rate = sum(window) / WINDOW
                if rate > CEILING:
                    firing = {"event": "rollback_trigger_fired",
                              "metric": "candidate error rate",
                              "threshold_ceiling": CEILING,
                              "observed_value": rate,
                              "window_requests": WINDOW,
                              "version_withdrawn": "1.1.0",
                              "act": "candidate share rewritten to "
                                     "0 percent"}
                    share = 0
        else:
            status, payload = serve(CHAMPION, "1.0.0", record)
            answered["1.0.0"] = answered.get("1.0.0", 0) + 1
        if firing is not None and i > 600:
            break
    after = {}
    for j in range(100):
        status, payload = serve(CHAMPION, "1.0.0",
                                requests[j % len(requests)])
        after[payload["model_version"]] = after.get(
            payload["model_version"], 0) + 1
    return {"firing_record": firing, "answered_by": answered,
            "candidate_errors": errors, "after_rollback": after,
            "final_candidate_share_percent": share}


if __name__ == "__main__":
    result = run_canary()
    print(json.dumps(result, indent=2))
