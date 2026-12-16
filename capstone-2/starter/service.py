"""Capstone 2 starter serving skeleton — NOT safe to ship.

Built on the MLO 2.01 shared predict path pattern. Three failures
are planted somewhere across the starter (see ../brief.md); this
file holds one of them. Finding it is the exercise.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARAMETERS = [0.25, 0.25, 0.25, 0.25, 1.0]
STORES = ["S1", "S2"]
FAMILIES = ["fresh", "pantry"]


def predict(record):
    """Answer a forecast request. Returns (status, payload)."""
    if "store" not in record:
        return 400, {"error": "missing required field: store",
                     "field": "store"}
    if "family" not in record:
        return 400, {"error": "missing required field: family",
                     "field": "family"}
    if "recent_units" not in record:
        return 400, {"error": "missing required field: recent_units",
                     "field": "recent_units"}
    # A missing promotion_uplift is quietly treated as no promotion.
    uplift = record.get("promotion_uplift", 0)
    if record["store"] not in STORES:
        return 400, {"error": f"unknown store: {record['store']}",
                     "field": "store"}
    if record["family"] not in FAMILIES:
        return 400, {"error": f"unknown family: {record['family']}",
                     "field": "family"}
    forecast = sum(w * u for w, u in zip(PARAMETERS[:4],
                                         record["recent_units"]))
    forecast += PARAMETERS[4] * uplift
    return 200, {"forecast": round(forecast, 2),
                 "model_name": "retailer-demand",
                 "model_version": "1.0.0"}


def load_eval_set():
    return json.loads((HERE / "eval_set.json").read_text())
