"""The local service under load for MLO 2.04.

The MLO 2.01 bundle's predict path behind the standard library's
HTTP server, with a small fixed amount of honest work per request
(a short deterministic computation standing in for feature
assembly), so that contention under concurrency is real on one
machine. Its artefact hash is verified against the registry record
before any load is applied.
"""
import csv
import hashlib
import json
import statistics
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

TOPIC = Path(__file__).resolve().parent.parent
DATA = TOPIC / "data"
PARAMETERS = [0.25, 0.25, 0.25, 0.25, 1.0]


def artefact_hash():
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


def verify_hash():
    registry = json.loads((DATA / "registry_record.json").read_text())
    digest = artefact_hash()
    if digest != registry["artefact_hash"]:
        raise RuntimeError(
            f"artefact hash mismatch: recomputed {digest}, registry "
            f"record holds {registry['artefact_hash']}")
    return digest


def _work(record):
    """A small fixed computation per request (feature assembly
    stand-in): deterministic, identical for every request."""
    acc = 0
    units = record["recent_units"]
    for i in range(4000):
        acc += (units[i % 4] * (i % 7 + 1)) % 13
    return acc


def make_handler():
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_POST(self):
            if self.path != "/predict":
                self.send_response(404)
                self.end_headers()
                return
            try:
                length = int(self.headers.get("Content-Length", 0))
                record = json.loads(self.rfile.read(length) or b"{}")
                for field in ("store", "family", "recent_units",
                              "promotion_uplift"):
                    if field not in record:
                        raise KeyError(field)
                _work(record)
                forecast = sum(
                    w * u for w, u in zip(PARAMETERS[:4],
                                          record["recent_units"]))
                forecast += PARAMETERS[4] * record["promotion_uplift"]
                payload = {"forecast": round(forecast, 2),
                           "model_name": "retailer-demand",
                           "model_version": "1.0.0"}
                body = json.dumps(payload).encode()
                self.send_response(200)
            except Exception as exc:  # refusal or failure: named, counted
                body = json.dumps({"error": str(exc)}).encode()
                self.send_response(400)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    return Handler


def start_server():
    server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler())
    return server, server.server_address[1]


if __name__ == "__main__":
    print(f"artefact hash verified: {verify_hash()}")
    server, port = start_server()
    print(f"serving on 127.0.0.1:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
