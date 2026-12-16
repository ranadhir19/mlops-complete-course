"""The reference model as parameters, shared by the 2.02 build.

retailer-demand 1.0.0 is a parameter vector: four lag weights and an
uplift coefficient. Scored over the course's own evaluation set,
these parameters reproduce the recorded figures (overall MAE 2.75,
fresh-food slice MAE 3.5) before any compressed figure is accepted.
"""
import json
from pathlib import Path

TOPIC = Path(__file__).resolve().parent.parent

PARAMETER_NAMES = ["lag_weight_1", "lag_weight_2", "lag_weight_3",
                   "lag_weight_4", "uplift_coefficient"]
ORIGINAL_PARAMETERS = [0.25, 0.25, 0.25, 0.25, 1.0]
PARENT = {"model_name": "retailer-demand", "model_version": "1.0.0",
          "artefact_hash": "7a5e8e68a1d04386"}


def predict(parameters, record):
    weights = parameters[:4]
    forecast = sum(w * u for w, u in zip(weights, record["recent_units"]))
    return forecast + parameters[4] * record["promotion_uplift"]


def evaluate(parameters, eval_set=None):
    if eval_set is None:
        eval_set = json.loads((TOPIC / "data" / "eval_set.json").read_text())
    errors, fresh = [], []
    for record in eval_set["records"]:
        err = abs(predict(parameters, record) - record["actual"])
        errors.append(err)
        if record["family"] == "fresh":
            fresh.append(err)
    return {"mae_overall": round(sum(errors) / len(errors), 4),
            "mae_fresh": round(sum(fresh) / len(fresh), 4),
            "n": len(errors)}
