"""Minimal on-disk registry: registers a candidate only when told to."""
import json, os

def load_registry(path):
    if not os.path.exists(path):
        return {"champion": None, "candidates": []}
    with open(path) as f:
        return json.load(f)

def save_registry(path, reg):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w") as f:
        json.dump(reg, f, indent=2, sort_keys=True)

def register_candidate(path, candidate, gate_report):
    reg = load_registry(path)
    entry = {"candidate": candidate, "status": "promotion-ready", "gate_report": gate_report}
    reg["candidates"].append(entry)
    save_registry(path, reg)
    return entry
