"""Self-recording experiment tracking for MLO 1.03.

Standard library only. A training run writes its own record as a side
effect of running: code version, data snapshot id and content hash,
the fully resolved parameter set (defaults included), the seed, the
environment, metrics from one shared evaluation path, and the
artefact location with its content hash. A run that crashes still
leaves a record, marked failed, with the error recorded.
"""
import hashlib
import json
import os
import platform
import sys

DEFAULT_PARAMS = {"window": 3, "smoothing": 0.0}


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"))


def content_hash(obj):
    return hashlib.sha256(canonical(obj).encode("utf-8")).hexdigest()


def _write_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, indent=2, sort_keys=True)
        fh.write("\n")


def _read_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


class Store:
    """On-disk layout for snapshots, runs, artefacts and code versions."""

    def __init__(self, root):
        self.root = root
        for sub in ("snapshots", "runs", "artefacts", "rebuilds"):
            os.makedirs(os.path.join(root, sub), exist_ok=True)
        self.code_file = os.path.join(root, "code_versions.json")
        if not os.path.exists(self.code_file):
            _write_json(self.code_file, {"known_code_versions": []})

    def snapshot_path(self, snapshot_id):
        return os.path.join(self.root, "snapshots", snapshot_id + ".json")

    def run_path(self, experiment, run_id):
        return os.path.join(self.root, "runs", experiment, run_id + ".json")

    def artefact_path(self, run_id):
        return os.path.join(self.root, "artefacts", run_id + ".json")

    def note_code_version(self, code_version):
        data = _read_json(self.code_file)
        if code_version not in data["known_code_versions"]:
            data["known_code_versions"].append(code_version)
            _write_json(self.code_file, data)

    def known_code_versions(self):
        return _read_json(self.code_file)["known_code_versions"]


def create_snapshot(store, snapshot_id, train_values, holdout_values,
                    pipeline_version, feature_version):
    snap = {
        "snapshot_id": snapshot_id,
        "train_values": list(train_values),
        "holdout_values": list(holdout_values),
        "pipeline_version": pipeline_version,
        "feature_version": feature_version,
    }
    snap["content_hash"] = content_hash(
        {k: snap[k] for k in ("train_values", "holdout_values",
                              "pipeline_version", "feature_version")})
    _write_json(store.snapshot_path(snapshot_id), snap)
    return snap


def load_snapshot(store, snapshot_id):
    path = store.snapshot_path(snapshot_id)
    if not os.path.exists(path):
        return None
    return _read_json(path)


def resolve_params(overrides=None):
    params = dict(DEFAULT_PARAMS)
    if overrides:
        params.update(overrides)
    return params


def train_forecast(train_values, params):
    """Deterministic toy forecaster: smoothed mean of the last window."""
    window = int(params["window"])
    smoothing = float(params["smoothing"])
    tail = train_values[-window:]
    mean = sum(tail) / len(tail)
    return mean * (1.0 - smoothing)


def evaluate(forecast, holdout_values):
    mae = sum(abs(forecast - v) for v in holdout_values) / len(holdout_values)
    score = 1.0 / (1.0 + mae)
    return {"mae": round(mae, 6), "score": round(score, 6),
            "holdout_size": len(holdout_values)}


def run_training(store, experiment, run_id, code_version, snapshot_id,
                 params=None, seed=42, simulate_crash=False):
    """Run one training execution; the record writes itself.

    Returns the run record. On a crash the record is still written,
    with status "failed", the error text, and no artefact.
    """
    resolved = resolve_params(params)
    record = {
        "run_id": run_id,
        "experiment": experiment,
        "code_version": code_version,
        "data_snapshot_id": snapshot_id,
        "params": resolved,
        "seed": seed,
        "environment": {
            "python": sys.version.split()[0],
            "platform": platform.system(),
            "dependencies": {"stdlib": "only"},
        },
        "status": "running",
        "metrics": None,
        "artefact_path": None,
        "artefact_hash": None,
        "error": None,
    }
    try:
        if snapshot_id is not None:
            snap = load_snapshot(store, snapshot_id)
            if snap is None:
                raise FileNotFoundError("snapshot not found: %s" % snapshot_id)
            record["data_content_hash"] = snap["content_hash"]
            record["pipeline_version"] = snap["pipeline_version"]
            record["feature_version"] = snap["feature_version"]
        else:
            record["data_content_hash"] = None
            snap = None
        store.note_code_version(code_version)
        if simulate_crash:
            raise RuntimeError("simulated crash mid-training")
        if snap is None:
            raise ValueError("cannot train without a data snapshot")
        forecast = train_forecast(snap["train_values"], resolved)
        artefact = {"model": "window-mean-forecaster", "forecast": forecast,
                    "window": resolved["window"],
                    "smoothing": resolved["smoothing"], "seed": seed}
        _write_json(store.artefact_path(run_id), artefact)
        record["artefact_path"] = store.artefact_path(run_id)
        record["artefact_hash"] = content_hash(artefact)
        record["metrics"] = evaluate(forecast, snap["holdout_values"])
        record["status"] = "completed"
    except Exception as exc:  # the memory keeps the failures too
        record["status"] = "failed"
        record["error"] = "%s: %s" % (type(exc).__name__, exc)
        record["artefact_path"] = None
        record["artefact_hash"] = None
    _write_json(store.run_path(experiment, run_id), record)
    return record


def load_run(store, experiment, run_id):
    path = store.run_path(experiment, run_id)
    if not os.path.exists(path):
        return None
    return _read_json(path)


def rebuild_from_record(store, run_record):
    """Rebuild an artefact from a run record alone and record evidence.

    Uses only what the record carries: snapshot id, resolved params,
    seed. Writes rebuilds/<run_id>.json and returns the evidence.
    """
    snap = load_snapshot(store, run_record["data_snapshot_id"])
    if snap is None:
        raise FileNotFoundError(
            "cannot rebuild: snapshot missing: %s" % run_record["data_snapshot_id"])
    forecast = train_forecast(snap["train_values"], run_record["params"])
    artefact = {"model": "window-mean-forecaster", "forecast": forecast,
                "window": run_record["params"]["window"],
                "smoothing": run_record["params"]["smoothing"],
                "seed": run_record["seed"]}
    rebuilt_hash = content_hash(artefact)
    metrics = evaluate(forecast, snap["holdout_values"])
    evidence = {
        "run_id": run_record["run_id"],
        "rebuilt_artefact_hash": rebuilt_hash,
        "original_artefact_hash": run_record["artefact_hash"],
        "hash_match": rebuilt_hash == run_record["artefact_hash"],
        "rebuilt_metrics": metrics,
        "original_metrics": run_record["metrics"],
        "metric_delta": abs(metrics["score"] - run_record["metrics"]["score"]),
    }
    _write_json(os.path.join(store.root, "rebuilds",
                             run_record["run_id"] + ".json"), evidence)
    return evidence
