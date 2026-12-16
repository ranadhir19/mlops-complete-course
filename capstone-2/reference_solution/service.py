"""Capstone 2 reference serving path: the contract, kept.

Every required field is required. A request missing a field, with a
wrongly typed value, or naming an unknown store or family is
refused with the field named — including promotion_uplift, which
the starter silently defaulted.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARAMETERS = [0.25, 0.25, 0.25, 0.25, 1.0]
STORES = ["S1", "S2"]
FAMILIES = ["fresh", "pantry"]
REQUIRED = ("store", "family", "recent_units", "promotion_uplift")


def predict(record):
    """Returns (status, payload): 200 with the contract's fields, or
    400 with the offending field named."""
    if not isinstance(record, dict):
        return 400, {"error": "request must be an object", "field": "request"}
    for field in REQUIRED:
        if field not in record:
            return 400, {"error": f"missing required field: {field}",
                         "field": field}
    if record["store"] not in STORES:
        return 400, {"error": f"unknown store: {record['store']}",
                     "field": "store"}
    if record["family"] not in FAMILIES:
        return 400, {"error": f"unknown family: {record['family']}",
                     "field": "family"}
    units = record["recent_units"]
    if (not isinstance(units, list) or len(units) != 4 or any(
            isinstance(v, bool) or not isinstance(v, (int, float))
            for v in units)):
        return 400, {"error": "field recent_units must be an array of "
                              "4 numbers", "field": "recent_units"}
    uplift = record["promotion_uplift"]
    if isinstance(uplift, bool) or not isinstance(uplift, (int, float)):
        return 400, {"error": "field promotion_uplift must be a number",
                     "field": "promotion_uplift"}
    forecast = sum(w * u for w, u in zip(PARAMETERS[:4], units))
    forecast += PARAMETERS[4] * uplift
    return 200, {"forecast": round(forecast, 2),
                 "model_name": "retailer-demand",
                 "model_version": "1.0.0"}


def load_eval_set():
    return json.loads((HERE / "eval_set.json").read_text())
