"""The one predict path for MLO 2.01.

Both servings in this topic (the HTTP API and the batch scorer) call
predict() here and nothing else calls the model directly, so the two
shapes can never quietly diverge. The model is the course's reference
model, retailer-demand: the forecast is a weighted sum of the four
recent weeks' units plus the point-in-time promotion uplift, exactly
the formula whose recorded evaluation figures are overall MAE 2.75
and fresh-food slice MAE 3.5.
"""
import json
from pathlib import Path


class ContractError(Exception):
    """A request refused under the contract; .field names the field."""

    def __init__(self, field, message):
        super().__init__(message)
        self.field = field


def load_bundle(bundle_dir):
    bundle_dir = Path(bundle_dir)
    manifest = json.loads((bundle_dir / "manifest.json").read_text())
    model = json.loads((bundle_dir / "model.json").read_text())
    if manifest["artefact_hash"] != model["artefact_hash"]:
        raise ContractError(
            "manifest", "bundle artefact hash does not match its manifest")
    return {"manifest": manifest, "model": model}


def validate_record(bundle, record):
    schema = bundle["model"]["feature_schema"]
    if not isinstance(record, dict):
        raise ContractError("request", "request must be an object")
    for field in schema["fields"]:
        name = field["name"]
        if name not in record:
            raise ContractError(name, f"missing required field: {name}")
        value = record[name]
        if field["type"] == "string":
            if not isinstance(value, str):
                raise ContractError(name, f"field {name} must be a string")
            if "values" in field and value not in field["values"]:
                raise ContractError(
                    name, f"unknown {name}: {value!r} is not served")
        elif field["type"] == "number":
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ContractError(name, f"field {name} must be a number")
        elif field["type"] == "array of 4 numbers":
            if (not isinstance(value, list) or len(value) != 4 or any(
                    isinstance(v, bool) or not isinstance(v, (int, float))
                    for v in value)):
                raise ContractError(
                    name, f"field {name} must be an array of 4 numbers")
    return record


def predict(bundle, record):
    """Validate under the contract, then forecast. One path only."""
    validate_record(bundle, record)
    params = bundle["model"]["parameters"]
    weights = params["lag_weights"]
    forecast = sum(w * u for w, u in zip(weights, record["recent_units"]))
    forecast += params["uplift_coefficient"] * record["promotion_uplift"]
    return {
        "forecast": round(forecast, 2),
        "model_name": bundle["manifest"]["model_name"],
        "model_version": bundle["manifest"]["model_version"],
    }
