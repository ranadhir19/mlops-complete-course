"""Bundle builder for retailer-demand 1.0.0 (MLO 2.01 Part C).

Reads the registry record, recomputes the registered artefact from
the course's own data with the Capstone 1 formula, and refuses to
build a bundle whose recomputed artefact hash does not match the
hash in the registry record: a bundle that cannot prove its identity
is not built.
"""
import csv
import hashlib
import json
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOPIC = HERE.parent
DATA = TOPIC / "data"
BUNDLE = TOPIC / "bundle"
SERVING_CODE_VERSION = "mlo-2.01-serving-1.0"
WINDOW = 4
TARGET_WEEK = 8


def load_sales(path):
    with open(path, newline="") as fh:
        rows = list(csv.DictReader(fh))
    clean, seen = [], set()
    for row in rows:
        key = (row["store"], row["family"], row["week"], row["units"])
        if key in seen:
            continue
        seen.add(key)
        units = int(row["units"])
        if units < 0:
            continue
        clean.append({"store": row["store"], "family": row["family"],
                      "week": int(row["week"]), "units": units})
    return clean


def load_promotions(path):
    with open(path, newline="") as fh:
        return [{"store": r["store"], "family": r["family"],
                 "week": int(r["week"]), "uplift": int(r["uplift"]),
                 "revision": int(r["revision"]),
                 "available_week": int(r["available_week"])}
                for r in csv.DictReader(fh)]


def pit_uplift(promos, store, family, week, decision_week):
    candidates = [p for p in promos
                  if p["store"] == store and p["family"] == family
                  and p["week"] == week
                  and p["available_week"] <= decision_week]
    if not candidates:
        return 0
    return max(candidates, key=lambda p: p["revision"])["uplift"]


def recompute_artefact():
    sales = load_sales(DATA / "sales_raw.csv")
    promos = load_promotions(DATA / "promotions.csv")
    groups = {}
    for row in sales:
        groups.setdefault((row["store"], row["family"]), []).append(row)
    preds = {}
    for (store, family), series in sorted(groups.items()):
        series.sort(key=lambda r: r["week"])
        train = [r["units"] for r in series
                 if TARGET_WEEK - WINDOW <= r["week"] < TARGET_WEEK]
        up = pit_uplift(promos, store, family, TARGET_WEEK, TARGET_WEEK - 1)
        preds[f"{store}|{family}"] = round(statistics.mean(train) + up, 2)
    # Metrics are recomputed from the same evaluation the registry holds.
    eval_set = json.loads((DATA / "eval_set.json").read_text())
    errors, fresh = [], []
    for rec in eval_set["records"]:
        forecast = statistics.mean(rec["recent_units"]) + rec["promotion_uplift"]
        err = abs(forecast - rec["actual"])
        errors.append(err)
        if rec["family"] == "fresh":
            fresh.append(err)
    metrics = {"mae_overall": round(statistics.mean(errors), 3),
               "mae_fresh": round(statistics.mean(fresh), 3),
               "target_week": TARGET_WEEK}
    artefact = {"model": "four-week-mean-plus-pit-uplift",
                "predictions": preds, "metrics": metrics}
    digest = hashlib.sha256(
        json.dumps(artefact, sort_keys=True).encode()).hexdigest()[:16]
    return artefact, digest


def build():
    registry = json.loads((DATA / "registry_record.json").read_text())
    artefact, digest = recompute_artefact()
    if digest != registry["artefact_hash"]:
        print(f"REFUSED: recomputed artefact hash {digest} does not match "
              f"the registry record {registry['artefact_hash']}")
        return 1
    BUNDLE.mkdir(exist_ok=True)
    model = {
        "model_name": registry["name"],
        "model_version": registry["version"],
        "artefact_hash": digest,
        "feature_schema": registry["feature_schema"],
        "parameters": {"lag_weights": [0.25, 0.25, 0.25, 0.25],
                       "uplift_coefficient": 1.0},
        "parameters_note": "forecast = sum(lag_weights * recent_units) + "
                           "uplift_coefficient * promotion_uplift; with "
                           "these parameters this is the registered "
                           "four-week mean plus point-in-time uplift.",
    }
    manifest = {
        "model_name": registry["name"],
        "model_version": registry["version"],
        "feature_schema_version": registry["feature_schema_version"],
        "serving_code_version": SERVING_CODE_VERSION,
        "artefact_hash": digest,
        "source": "registry record for retailer-demand 1.0.0 (MLO 1.03 "
                  "pattern); artefact recomputed and hash-verified at "
                  "build time",
    }
    (BUNDLE / "model.json").write_text(json.dumps(model, indent=2) + "\n")
    (BUNDLE / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"bundle built: {BUNDLE}")
    print(f"manifest: model {manifest['model_name']} "
          f"{manifest['model_version']}, schema "
          f"{manifest['feature_schema_version']}, code "
          f"{manifest['serving_code_version']}, artefact {digest}")
    return 0


if __name__ == "__main__":
    sys.exit(build())
