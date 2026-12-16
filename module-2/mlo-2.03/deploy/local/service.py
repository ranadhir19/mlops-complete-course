"""The two local service instances for the MLO 2.03 canary.

Champion: retailer-demand 1.0.0 (the registered model; its artefact
hash is recomputed from the course data and checked against the
registry record). Candidate: retailer-demand 1.1.0, a window-three
variant whose artefact hash is the canonical hash of its parameter
artefact, also held in the registry records file.

Both instances answer through the same contract as MLO 2.01:
malformed requests are refused with the field named. The candidate
carries a fault switch used by the deployment run to drive it across
its error ceiling deliberately: with the fault on, the candidate
errors on every fresh-food request. The switch exists so the
rollback trigger's firing is a real event in a real run, not a
narrated one.
"""
import csv
import hashlib
import json
import statistics
from pathlib import Path

TOPIC = Path(__file__).resolve().parent.parent.parent
DATA = TOPIC / "data"

CHAMPION_PARAMETERS = [0.25, 0.25, 0.25, 0.25, 1.0]
CANDIDATE_PARAMETERS = [1 / 3, 1 / 3, 1 / 3, 0.0, 1.0]
STORES = ["S1", "S2"]
FAMILIES = ["fresh", "pantry"]


def candidate_artefact_hash():
    artefact = {"model": "three-week-mean-plus-pit-uplift",
                "parameters": CANDIDATE_PARAMETERS}
    return hashlib.sha256(
        json.dumps(artefact, sort_keys=True).encode()).hexdigest()[:16]


def champion_artefact_hash():
    with open(DATA / "sales_raw.csv", newline="") as fh:
        rows = list(csv.DictReader(fh))
    clean, seen = [], set()
    for row in rows:
        key = (row["store"], row["family"], row["week"], row["units"])
        if key in seen:
            continue
        seen.add(key)
        if int(row["units"]) < 0:
            continue
        clean.append({"store": row["store"], "family": row["family"],
                      "week": int(row["week"]), "units": int(row["units"])})
    with open(DATA / "promotions.csv", newline="") as fh:
        promos = [{"store": r["store"], "family": r["family"],
                   "week": int(r["week"]), "uplift": int(r["uplift"]),
                   "revision": int(r["revision"]),
                   "available_week": int(r["available_week"])}
                  for r in csv.DictReader(fh)]
    groups = {}
    for row in clean:
        groups.setdefault((row["store"], row["family"]), []).append(row)
    preds = {}
    for (store, family), series in sorted(groups.items()):
        series.sort(key=lambda r: r["week"])
        train = [r["units"] for r in series if 4 <= r["week"] < 8]
        ups = [p for p in promos if p["store"] == store
               and p["family"] == family and p["week"] == 8
               and p["available_week"] <= 7]
        up = max(ups, key=lambda p: p["revision"])["uplift"] if ups else 0
        preds[f"{store}|{family}"] = round(statistics.mean(train) + up, 2)
    eval_set = json.loads((DATA / "eval_set.json").read_text())
    errors, fresh = [], []
    for rec in eval_set["records"]:
        forecast = statistics.mean(rec["recent_units"]) + rec["promotion_uplift"]
        err = abs(forecast - rec["actual"])
        errors.append(err)
        if rec["family"] == "fresh":
            fresh.append(err)
    artefact = {"model": "four-week-mean-plus-pit-uplift",
                "predictions": preds,
                "metrics": {"mae_overall": round(statistics.mean(errors), 3),
                            "mae_fresh": round(statistics.mean(fresh), 3),
                            "target_week": 8}}
    return hashlib.sha256(
        json.dumps(artefact, sort_keys=True).encode()).hexdigest()[:16]


def verify_hashes():
    records = json.loads((DATA / "registry_records.json").read_text())
    got = {"1.0.0": champion_artefact_hash(),
           "1.1.0": candidate_artefact_hash()}
    for version, digest in got.items():
        expected = records[version]["artefact_hash"]
        if digest != expected:
            raise RuntimeError(
                f"artefact hash mismatch for {version}: recomputed "
                f"{digest}, registry record holds {expected}")
    return got


class ServiceInstance:
    def __init__(self, version, parameters, fault_on=False):
        self.version = version
        self.parameters = parameters
        self.fault_on = fault_on

    def handle(self, record):
        """Returns (status, payload). 200 with the contract's fields,
        400 for a contract refusal, 500 for an instance error."""
        for field in ("store", "family", "recent_units", "promotion_uplift"):
            if field not in record:
                return 400, {"error": f"missing required field: {field}",
                             "field": field}
        if record["store"] not in STORES:
            return 400, {"error": f"unknown store: {record['store']}",
                         "field": "store"}
        if record["family"] not in FAMILIES:
            return 400, {"error": f"unknown family: {record['family']}",
                         "field": "family"}
        if self.fault_on and record["family"] == "fresh":
            return 500, {"error": "candidate instance fault (injected for "
                                  "the rollback demonstration)"}
        weights = self.parameters[:4]
        forecast = sum(w * u for w, u in zip(weights, record["recent_units"]))
        forecast += self.parameters[4] * record["promotion_uplift"]
        return 200, {"forecast": round(forecast, 2),
                     "model_name": "retailer-demand",
                     "model_version": self.version}
