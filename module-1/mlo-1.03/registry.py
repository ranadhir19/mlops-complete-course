"""Minimal on-disk model registry for MLO 1.03.

Standard library only. One directory per model name, one record per
version. Stage changes happen only through Registry.transition,
which refuses a transition whose required evidence is absent and
names the missing evidence. Promotion to production is gated by the
three criteria of the lesson: evaluation threshold, reproducibility
evidence, and complete lineage.
"""
import json
import os
from datetime import datetime, timezone

import tracking


class RefusalError(Exception):
    """A stage transition was refused; the message names the evidence."""


def _write_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, indent=2, sort_keys=True)
        fh.write("\n")


def _read_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _now():
    return datetime.now(timezone.utc).isoformat()


class Registry:
    def __init__(self, store):
        self.store = store
        self.root = os.path.join(store.root, "registry")
        os.makedirs(self.root, exist_ok=True)

    def version_path(self, name, version):
        return os.path.join(self.root, name, version + ".json")

    def register(self, name, version, run_record, actor="automation"):
        if run_record["status"] != "completed":
            raise RefusalError(
                "cannot register run %s: status is %s, not completed"
                % (run_record["run_id"], run_record["status"]))
        rec = {
            "name": name,
            "version": version,
            "run_id": run_record["run_id"],
            "experiment": run_record["experiment"],
            "artefact_hash": run_record["artefact_hash"],
            "artefact_path": run_record["artefact_path"],
            "stage": "candidate",
            "stage_history": [{
                "from": None, "to": "candidate", "actor": actor,
                "timestamp": _now(),
                "evidence": "registered from run %s" % run_record["run_id"],
            }],
        }
        _write_json(self.version_path(name, version), rec)
        return rec

    def load(self, name, version):
        path = self.version_path(name, version)
        if not os.path.exists(path):
            return None
        return _read_json(path)

    def promotion_check(self, name, version, threshold=0.80, tolerance=0.001):
        """Verify the three promotion criteria from records alone."""
        rec = self.load(name, version)
        if rec is None:
            raise RefusalError("no such registered version: %s %s" % (name, version))
        run = tracking.load_run(self.store, rec["experiment"], rec["run_id"])
        verdicts = {}

        # Criterion 1: evaluation threshold on the recorded metric.
        if run is None or run["metrics"] is None:
            verdicts["threshold"] = (False, "no recorded metrics for run %s"
                                     % rec["run_id"])
        elif run["metrics"]["score"] >= threshold:
            verdicts["threshold"] = (True, "score %.6f >= threshold %.3f"
                                      % (run["metrics"]["score"], threshold))
        else:
            verdicts["threshold"] = (False, "score %.6f below threshold %.3f"
                                      % (run["metrics"]["score"], threshold))

        # Criterion 2: reproducibility evidence (a rebuild record).
        rebuild_path = os.path.join(self.store.root, "rebuilds",
                                    rec["run_id"] + ".json")
        if not os.path.exists(rebuild_path):
            verdicts["reproducibility"] = (
                False, "missing rebuild evidence: no rebuild record for run %s"
                % rec["run_id"])
        else:
            ev = _read_json(rebuild_path)
            if ev["hash_match"] or ev["metric_delta"] <= tolerance:
                verdicts["reproducibility"] = (
                    True, "rebuild evidence present; hash_match=%s, "
                    "metric_delta=%.6f within tolerance %.3f"
                    % (ev["hash_match"], ev["metric_delta"], tolerance))
            else:
                verdicts["reproducibility"] = (
                    False, "rebuild does not match: metric_delta=%.6f "
                    "exceeds tolerance %.3f" % (ev["metric_delta"], tolerance))

        # Criterion 3: lineage completeness.
        chain, broken = lineage_query(self.store, self, name, version)
        if broken is None:
            verdicts["lineage"] = (True, "every link resolves")
        else:
            verdicts["lineage"] = (False, "broken link: %s" % broken)
        return verdicts

    def transition(self, name, version, to_stage, actor="automation",
                   threshold=0.80):
        rec = self.load(name, version)
        if rec is None:
            raise RefusalError("no such registered version: %s %s" % (name, version))
        allowed = {("candidate", "staging"), ("staging", "production")}
        if (rec["stage"], to_stage) not in allowed:
            raise RefusalError("transition %s -> %s is not a stage step"
                               % (rec["stage"], to_stage))
        if to_stage == "staging":
            if not rec["artefact_hash"]:
                raise RefusalError(
                    "missing evidence for staging: artefact hash absent")
            evidence = "artefact hash recorded: %s" % rec["artefact_hash"]
        else:  # production: all three criteria must pass
            verdicts = self.promotion_check(name, version, threshold=threshold)
            failed = [k for k, (ok, _msg) in verdicts.items() if not ok]
            if failed:
                detail = "; ".join("%s (%s)" % (k, verdicts[k][1]) for k in failed)
                raise RefusalError(
                    "promotion refused: failing criteria: %s" % detail)
            evidence = "promotion check passed: " + "; ".join(
                "%s: %s" % (k, v[1]) for k, v in sorted(verdicts.items()))
        rec["stage_history"].append({
            "from": rec["stage"], "to": to_stage, "actor": actor,
            "timestamp": _now(), "evidence": evidence})
        rec["stage"] = to_stage
        _write_json(self.version_path(name, version), rec)
        return rec

    def production_version(self, name):
        model_dir = os.path.join(self.root, name)
        if not os.path.isdir(model_dir):
            return None
        for fname in sorted(os.listdir(model_dir)):
            rec = _read_json(os.path.join(model_dir, fname))
            if rec["stage"] == "production":
                return rec
        return None


def lineage_query(store, registry, name, version):
    """Walk a registered version back to data and code.

    Returns (chain, broken) where broken is None when every link
    resolves, otherwise a string naming the exact broken link.
    """
    rec = registry.load(name, version)
    if rec is None:
        return {}, "registered version not found: %s %s" % (name, version)
    chain = {"model": "%s %s" % (name, version),
             "artefact_hash": rec["artefact_hash"]}
    if not rec["artefact_path"] or not os.path.exists(rec["artefact_path"]):
        return chain, "version -> artefact: artefact file missing at %s" % rec["artefact_path"]
    artefact = _read_json(rec["artefact_path"])
    if tracking.content_hash(artefact) != rec["artefact_hash"]:
        return chain, "version -> artefact: artefact hash does not match the registry record"
    chain["run_id"] = rec["run_id"]
    run = tracking.load_run(store, rec["experiment"], rec["run_id"])
    if run is None:
        return chain, "version -> run: run record missing for run %s" % rec["run_id"]
    chain["params"] = run["params"]
    chain["metrics"] = run["metrics"]
    chain["seed"] = run["seed"]
    if not run["data_snapshot_id"]:
        return chain, ("run -> data snapshot: run %s recorded no data "
                       "snapshot (the run was launched by hand and its "
                       "data input was never recorded)" % run["run_id"])
    snap = tracking.load_snapshot(store, run["data_snapshot_id"])
    if snap is None:
        return chain, ("run -> data snapshot: snapshot file missing for "
                       "snapshot %s" % run["data_snapshot_id"])
    if snap["content_hash"] != run["data_content_hash"]:
        return chain, ("run -> data snapshot: snapshot %s content hash "
                       "does not match the run record" % run["data_snapshot_id"])
    chain["data_snapshot_id"] = snap["snapshot_id"]
    chain["data_content_hash"] = snap["content_hash"]
    chain["pipeline_version"] = snap["pipeline_version"]
    chain["feature_version"] = snap["feature_version"]
    if run["code_version"] not in store.known_code_versions():
        return chain, ("run -> code: code version %s is not in the known "
                       "code versions" % run["code_version"])
    chain["code_version"] = run["code_version"]
    return chain, None


def format_verdicts(verdicts):
    lines = []
    for key in ("threshold", "reproducibility", "lineage"):
        ok, msg = verdicts[key]
        lines.append("  %-16s %s - %s" % (key, "PASS" if ok else "FAIL", msg))
    return "\n".join(lines)
