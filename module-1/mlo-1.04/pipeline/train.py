"""Self-recording training step: per-family mean predictor (stdlib only).

Records code/data/params/metrics/artefact/environment/seed, in the
spirit of the MLO 1.03 run record, including for the promo effect.
Model form: prediction = family_mean + promo_effect * is_promo.
"""
import hashlib, json, os, platform, random, sys

PROMO_EFFECT_DEFAULT = 10.0

def _hash_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        h.update(f.read())
    return h.hexdigest()

def train(snapshot_path, rows, out_dir, seed=7, promo_effect=None, fresh_bias=0.0):
    """fresh_bias is a deliberate weakening knob used only by the
    slice-refusal demonstration/test: it shifts fresh predictions."""
    by_family = {}
    promo_diffs = []
    for r in rows:
        if r.get("units_sold") is None:
            continue
        by_family.setdefault(r["family"], []).append(r)
    family_means = {}
    for fam, rs in by_family.items():
        base = [r["units_sold"] - (PROMO_EFFECT_DEFAULT if r["is_promo"] else 0.0) for r in rs]
        family_means[fam] = sum(base) / len(base)
    if fresh_bias:
        family_means["fresh"] = family_means.get("fresh", 0.0) + fresh_bias
    model = {"kind": "per_family_mean", "family_means": family_means,
             "promo_effect": PROMO_EFFECT_DEFAULT if promo_effect is None else promo_effect,
             "seed": seed}
    os.makedirs(out_dir, exist_ok=True)
    model_path = os.path.join(out_dir, "candidate.json")
    with open(model_path, "w") as f:
        json.dump(model, f, indent=2, sort_keys=True)
    # training MAE on the snapshot itself (recorded, not a gate)
    errs = []
    for r in rows:
        if r.get("units_sold") is None:
            continue
        pred = predict(model, r)
        errs.append(abs(pred - r["units_sold"]))
    record = {
        "code_version": _hash_file(os.path.abspath(__file__))[:12],
        "data_snapshot": snapshot_path,
        "data_hash": _hash_file(snapshot_path)[:12] if os.path.exists(snapshot_path) else "in-memory",
        "parameters": {"seed": seed, "fresh_bias": fresh_bias, "promo_effect": model["promo_effect"]},
        "metrics": {"train_mae": round(sum(errs) / len(errs), 4) if errs else None},
        "artefact": model_path,
        "environment": {"python": platform.python_version()},
        "seed": seed,
    }
    with open(os.path.join(out_dir, "training_record.json"), "w") as f:
        json.dump(record, f, indent=2, sort_keys=True)
    return model, record

def predict(model, row):
    base = model["family_means"].get(row["family"], 0.0)
    return base + (model["promo_effect"] if row.get("is_promo") else 0.0)
