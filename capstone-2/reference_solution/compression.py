"""Capstone 2 reference compression report: every line, every slice.

Reports size, overall MAE and fresh-food slice MAE for the original
and each variant, then decides from the full table against both
stated maxima (overall at most 5.0, fresh-food slice at most 4.03)
and the MLO 2.02 size rule. The starter's trap variant is measured
here too — including the slice its own report never computed.
"""
import json
import struct
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARAMETERS = [0.25, 0.25, 0.25, 0.25, 1.0]
MAX_OVERALL_MAE = 5.0
MAX_FRESH_MAE = 4.03


def forecast(parameters, record):
    return (sum(w * u for w, u in zip(parameters[:4],
                                      record["recent_units"]))
            + parameters[4] * record["promotion_uplift"])


def evaluate(predict_fn, eval_set):
    errors, fresh = [], []
    for record in eval_set["records"]:
        err = abs(predict_fn(record) - record["actual"])
        errors.append(err)
        if record["family"] == "fresh":
            fresh.append(err)
    return {"mae_overall": round(sum(errors) / len(errors), 4),
            "mae_fresh": round(sum(fresh) / len(fresh), 4)}


def quantised_parameters():
    low, high = min(PARAMETERS), max(PARAMETERS)
    scale = (high - low) / 255.0
    levels = [min(255, max(0, round((v - low) / scale))) for v in PARAMETERS]
    return [low + level * scale for level in levels], levels


def report():
    eval_set = json.loads((HERE / "eval_set.json").read_text())
    q_params, q_levels = quantised_parameters()
    variants = [
        {"name": "original", "size_bytes": len(struct.pack("<5d", *PARAMETERS)),
         **evaluate(lambda r: forecast(PARAMETERS, r), eval_set)},
        {"name": "int8-quantised (MLO 2.02 method)",
         "size_bytes": len(struct.pack("<5B", *q_levels))
         + len(struct.pack("<2d", min(PARAMETERS),
                           (max(PARAMETERS) - min(PARAMETERS)) / 255.0)),
         **evaluate(lambda r: forecast(q_params, r), eval_set)},
        {"name": "starter trap variant (output quantised to tens)",
         "size_bytes": len(struct.pack("<4d", *[
             round(forecast(PARAMETERS, rec) / 10.0) * 10
             for rec in eval_set["records"]])),
         **evaluate(lambda r: round(forecast(PARAMETERS, r) / 10.0) * 10,
                    eval_set)},
    ]
    for variant in variants:
        variant["decision"] = (
            "ADOPT" if (variant["mae_overall"] <= MAX_OVERALL_MAE
                        and variant["mae_fresh"] <= MAX_FRESH_MAE
                        and variant["size_bytes"] < variants[0]["size_bytes"])
            else "REJECT")
    variants[0]["decision"] = "IN SERVICE (baseline)"
    return {"max_overall_mae": MAX_OVERALL_MAE,
            "max_fresh_mae": MAX_FRESH_MAE, "variants": variants}


if __name__ == "__main__":
    result = report()
    for variant in result["variants"]:
        print(f"{variant['name']}: {variant['size_bytes']} bytes, overall "
              f"MAE {variant['mae_overall']}, fresh MAE "
              f"{variant['mae_fresh']} -> {variant['decision']}")
