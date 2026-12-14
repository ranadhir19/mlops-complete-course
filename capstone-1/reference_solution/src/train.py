"""Deterministic training + evaluation with a self-written run record.

Model: forecast for the target week is the mean of the previous
four weeks' validated units, plus the point-in-time promotion
uplift for the target week. No randomness: the same inputs always
produce the same artefact, which is what makes the registry's
rebuild check (MLO 1.03 pattern) meaningful.
"""
import hashlib, json, statistics

WINDOW = 4
TARGET_WEEK = 8
CODE_VERSION = "capstone1-reference-1.0"

def file_hash(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()[:16]

def build(sales, promos):
    groups = {}
    for r in sales:
        groups.setdefault((r["store"], r["family"]), []).append(r)
    preds, per_key = {}, {}
    for (store, family), series in sorted(groups.items()):
        series.sort(key=lambda r: r["week"])
        train = [r["units"] for r in series
                 if TARGET_WEEK - WINDOW <= r["week"] < TARGET_WEEK]
        actual = [r["units"] for r in series if r["week"] == TARGET_WEEK][0]
        from src.features import pit_uplift
        up = pit_uplift(promos, store, family, TARGET_WEEK, TARGET_WEEK - 1)
        forecast = statistics.mean(train) + up
        preds[f"{store}|{family}"] = round(forecast, 2)
        per_key[f"{store}|{family}"] = {
            "forecast": round(forecast, 2), "actual": actual,
            "abs_error": round(abs(forecast - actual), 3),
            "family": family, "uplift_applied": up}
    overall = statistics.mean(v["abs_error"] for v in per_key.values())
    fresh = [v["abs_error"] for v in per_key.values() if v["family"] == "fresh"]
    metrics = {"mae_overall": round(overall, 3),
               "mae_fresh": round(statistics.mean(fresh), 3),
               "target_week": TARGET_WEEK}
    artefact = {"model": "four-week-mean-plus-pit-uplift",
                "predictions": preds, "metrics": metrics}
    artefact_hash = hashlib.sha256(
        json.dumps(artefact, sort_keys=True).encode()).hexdigest()[:16]
    return artefact, artefact_hash, per_key

def run(sales_path, promo_path):
    from src.validate_data import load_sales
    from src.features import load_promotions
    sales, report = load_sales(sales_path)
    promos = load_promotions(promo_path)
    artefact, artefact_hash, per_key = build(sales, promos)
    record = {"code_version": CODE_VERSION,
              "data_hash_sales": file_hash(sales_path),
              "data_hash_promotions": file_hash(promo_path),
              "validation_report": report,
              "parameters": {"window": WINDOW, "target_week": TARGET_WEEK},
              "metrics": artefact["metrics"],
              "artefact_hash": artefact_hash,
              "per_key": per_key}
    return artefact, record
