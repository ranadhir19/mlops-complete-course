"""Capstone 2 starter compression script — NOT safe to ship.

Compresses the served output table by quantising each forecast to
the nearest ten units (a coarser stored table is a smaller stored
table), then judges the variant. Somewhere in how it judges is the
second planted failure (see ../brief.md).
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARAMETERS = [0.25, 0.25, 0.25, 0.25, 1.0]
MAX_OVERALL_MAE = 5.0
MAX_FRESH_MAE = 4.03


def forecast(parameters, record):
    return (sum(w * u for w, u in zip(parameters[:4],
                                      record["recent_units"]))
            + parameters[4] * record["promotion_uplift"])


def quantised_forecast(parameters, record):
    return round(forecast(parameters, record) / 10.0) * 10


def report():
    eval_set = json.loads((HERE / "eval_set.json").read_text())
    errors = [abs(quantised_forecast(PARAMETERS, rec) - rec["actual"])
              for rec in eval_set["records"]]
    overall = round(sum(errors) / len(errors), 4)
    decision = "ADOPT" if overall <= MAX_OVERALL_MAE else "REJECT"
    return {"variant": "output-quantised-to-tens",
            "mae_overall": overall,
            "max_overall_mae": MAX_OVERALL_MAE,
            "decision": decision}


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
