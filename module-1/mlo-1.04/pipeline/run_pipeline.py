"""Five-stage local pipeline runner: record, code tests, data tests, train, evaluate.

A stage failure halts the pipeline, writes the failure and its evidence
into the run record, and exits non-zero. Nothing is registered on failure.
Usage:
  python3 -m pipeline.run_pipeline --snapshot data/honest_snapshot.json \
      [--eval data/eval_set.json] [--registry <path>] [--out <dir>] [--fresh-bias 0]
"""
import argparse, hashlib, importlib.util, json, os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from pipeline.data_validation import load_snapshot, validate_snapshot
from pipeline import train as train_mod
from pipeline.evaluate_gate import run_gate
from pipeline.registry import load_registry

BASE = os.path.join(os.path.dirname(__file__), "..")

def _load_gates():
    with open(os.path.join(BASE, "pipeline", "gates.json")) as f:
        return json.load(f)

def _run_code_tests():
    """Run tests/test_code.py's checks as stage 2 (imported, not shelled)."""
    sys.path.insert(0, BASE)
    from tests.test_code import run_all
    return run_all()

def run_pipeline(snapshot_path, eval_path=None, registry_path=None, out_dir=None, fresh_bias=0.0):
    gates = _load_gates()
    out_dir = out_dir or tempfile.mkdtemp(prefix="mlops-run-")
    os.makedirs(out_dir, exist_ok=True)
    eval_path = eval_path or os.path.join(BASE, "data", "eval_set.json")
    registry_path = registry_path or os.path.join(out_dir, "registry.json")
    record = {"snapshot": snapshot_path, "gates_version": gates["version"], "stages": []}
    def finish(code):
        record["exit_code"] = code
        with open(os.path.join(out_dir, "run_record.json"), "w") as f:
            json.dump(record, f, indent=2, sort_keys=True)
        print(json.dumps(record, indent=2))
        return code
    # Stage 1: record the change
    h = hashlib.sha256()
    with open(snapshot_path, "rb") as f:
        h.update(f.read())
    record["identity"] = {"snapshot_hash": h.hexdigest()[:12], "snapshot": snapshot_path}
    record["stages"].append({"stage": 1, "name": "record", "passed": True})
    # Stage 2: code tests
    code_ok, code_detail = _run_code_tests()
    record["stages"].append({"stage": 2, "name": "code_tests", "passed": code_ok, "detail": code_detail})
    if not code_ok:
        record["halted_at"] = "code_tests"
        return finish(1)
    # Stage 3: data tests
    rows = load_snapshot(snapshot_path)
    data_report = validate_snapshot(rows, gates)
    with open(os.path.join(out_dir, "data_report.json"), "w") as f:
        json.dump(data_report, f, indent=2)
    record["stages"].append({"stage": 3, "name": "data_tests", "passed": data_report["passed"], "report": "data_report.json"})
    if not data_report["passed"]:
        record["halted_at"] = "data_tests"
        failed = [a for a in data_report["assertions"] if not a["passed"]]
        record["failed_assertions"] = failed
        print("PIPELINE HALTED at stage 3 (data_tests). Failed assertions:")
        for a in failed:
            print(f"  HALT {a['kind']}/{a['name']}: measured={a['measured']} bound={a['bound']}")
        return finish(1)
    # Stage 4: train (self-recording)
    model, train_record = train_mod.train(snapshot_path, rows, out_dir, fresh_bias=fresh_bias)
    record["stages"].append({"stage": 4, "name": "train", "passed": True, "training_record": train_record})
    # Stage 5: evaluation gate
    eval_rows = load_snapshot(eval_path)
    reg = load_registry(registry_path)
    champion = reg.get("champion_model")
    gate_report = run_gate(model, champion, eval_rows, gates, registry_path=registry_path)
    with open(os.path.join(out_dir, "gate_report.json"), "w") as f:
        json.dump(gate_report, f, indent=2)
    record["stages"].append({"stage": 5, "name": "evaluation_gate", "passed": gate_report["passed"], "report": "gate_report.json"})
    if not gate_report["passed"]:
        record["halted_at"] = "evaluation_gate"
        record["gate_report"] = gate_report
        print("EVALUATION GATE REFUSED the candidate. Checks:")
        for c in gate_report["checks"]:
            print(f"  {'PASS' if c['passed'] else 'REFUSE'} {c['name']}: measured={c['measured']} bound={c['bound']}")
        return finish(1)
    record["registered"] = True
    return finish(0)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--snapshot", required=True)
    ap.add_argument("--eval", dest="eval_path", default=None)
    ap.add_argument("--registry", default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--fresh-bias", type=float, default=0.0)
    a = ap.parse_args()
    sys.exit(run_pipeline(a.snapshot, a.eval_path, a.registry, a.out, a.fresh_bias))

if __name__ == "__main__":
    main()
