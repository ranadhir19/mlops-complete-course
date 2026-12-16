"""Trigger evaluator for MLO 3.02: reads a monitoring record and
the policy file, writes a per-door trigger record."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load_policy():
    return json.loads((HERE / "policy.json").read_text())


def evaluate_triggers(record, policy=None):
    policy = policy or load_policy()
    doors = {}
    sched = policy["doors"]["scheduled"]
    doors["scheduled"] = {
        "figure": record["new_labelled_rows"], "line": sched["minimum_rows"],
        "open": record["new_labelled_rows"] >= sched["minimum_rows"],
        "evidence": "monitoring record new_labelled_rows",
        "owner": sched["owner"], "allowed_action": sched["allowed_action"],
    }
    perf = policy["doors"]["performance"]
    doors["performance"] = {
        "figure": {"overall_mae": record["overall_mae"],
                   "fresh_food_mae": record["fresh_food_mae"]},
        "line": {"overall": perf["overall_line"],
                 "fresh_food": perf["fresh_food_line"]},
        "open": (record["overall_mae"] >= perf["overall_line"]
                 or record["fresh_food_mae"] >= perf["fresh_food_line"]),
        "evidence": "arrived labels on clean data (MLO 3.01 record)",
        "owner": perf["owner"], "allowed_action": perf["allowed_action"],
    }
    data = policy["doors"]["data"]
    doors["data"] = {
        "figure": {"tvd": record["tvd"], "psi": record["psi"]},
        "line": {"tvd": data["tvd_line"], "psi": data["psi_line"]},
        "open": record["tvd"] >= data["tvd_line"] or record["psi"] >= data["psi_line"],
        "evidence": "drift on quality-passed windows (MLO 3.01 record)",
        "owner": data["owner"], "allowed_action": data["allowed_action"],
    }
    return {"doors": doors,
            "any_open": any(d["open"] for d in doors.values())}
