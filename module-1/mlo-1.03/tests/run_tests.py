"""Tests for MLO 1.03 tracking + registry. Plain python3, stdlib only.

Run: python3 tests/run_tests.py   (exit 0 = all pass)
Demonstrates: reproducibility property; crashed run still recorded;
promotion REFUSED for missing rebuild evidence, then PASSED after a
rebuild from the record alone; each single failing criterion named;
broken lineage link reported at the right place by the lineage query.
"""
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.dirname(HERE)
sys.path.insert(0, TOP)

import registry as registry_mod  # noqa: E402
import tracking  # noqa: E402

FAILURES = []


def check(label, cond, detail=""):
    print("%s %s %s" % ("PASS" if cond else "FAIL", label, detail))
    if not cond:
        FAILURES.append(label)


def fresh_store():
    root = tempfile.mkdtemp(prefix="mlo103-test-")
    store = tracking.Store(root)
    snap = tracking.create_snapshot(
        store, "sales-2026-w02", [10, 12, 11, 13, 12, 14, 13],
        [13, 13, 13], pipeline_version="pipe-1.02.3",
        feature_version="feat-1.02.2")
    return root, store, snap


def test_reproducibility_property():
    root, store, snap = fresh_store()
    try:
        a = tracking.run_training(store, "exp", "run-a", "commit-1",
                                  snap["snapshot_id"], params={"window": 3})
        b = tracking.run_training(store, "exp", "run-b", "commit-1",
                                  snap["snapshot_id"], params={"window": 3})
        check("reproducibility: same record inputs -> matching artefact hashes",
              a["artefact_hash"] == b["artefact_hash"],
              a["artefact_hash"][:16])
    finally:
        shutil.rmtree(root, ignore_errors=True)


def test_crashed_run_recorded():
    root, store, snap = fresh_store()
    try:
        rec = tracking.run_training(store, "exp", "run-x", "commit-1",
                                    snap["snapshot_id"], simulate_crash=True)
        on_disk = tracking.load_run(store, "exp", "run-x")
        check("crashed run still leaves a failed record",
              on_disk is not None and on_disk["status"] == "failed"
              and "simulated crash" in on_disk["error"]
              and on_disk["artefact_hash"] is None,
              "status=%s error=%s" % (rec["status"], rec["error"]))
    finally:
        shutil.rmtree(root, ignore_errors=True)


def test_promotion_refused_then_passes():
    root, store, snap = fresh_store()
    try:
        run = tracking.run_training(store, "exp", "run-1", "commit-1",
                                    snap["snapshot_id"], params={"window": 3})
        reg = registry_mod.Registry(store)
        reg.register("demand-forecast", "v1", run)
        reg.transition("demand-forecast", "v1", "staging")

        verdicts = reg.promotion_check("demand-forecast", "v1")
        print("promotion check before rebuild:")
        print(registry_mod.format_verdicts(verdicts))
        check("before rebuild: reproducibility criterion FAILS",
              verdicts["reproducibility"][0] is False)
        check("before rebuild: threshold and lineage PASS",
              verdicts["threshold"][0] and verdicts["lineage"][0])
        refused = None
        try:
            reg.transition("demand-forecast", "v1", "production")
        except registry_mod.RefusalError as exc:
            refused = str(exc)
        check("promotion REFUSED for missing rebuild evidence",
              refused is not None and "reproducibility" in refused
              and "missing rebuild evidence" in refused,
              refused or "no refusal raised")
        check("stage unchanged after refusal",
              reg.load("demand-forecast", "v1")["stage"] == "staging")

        evidence = tracking.rebuild_from_record(store, run)
        check("rebuild from the record alone matches the original artefact",
              evidence["hash_match"] is True)
        verdicts = reg.promotion_check("demand-forecast", "v1")
        print("promotion check after rebuild:")
        print(registry_mod.format_verdicts(verdicts))
        check("after rebuild: all three criteria PASS",
              all(ok for ok, _ in verdicts.values()))
        rec = reg.transition("demand-forecast", "v1", "production")
        check("promotion PASSED after rebuild; stage=production with evidence",
              rec["stage"] == "production"
              and "promotion check passed" in rec["stage_history"][-1]["evidence"])
        check("registry answers the serving question with one version",
              reg.production_version("demand-forecast")["version"] == "v1")
    finally:
        shutil.rmtree(root, ignore_errors=True)


def test_each_criterion_named_when_failing():
    root, store, snap = fresh_store()
    try:
        # Threshold failure: a poor window on skewed data.
        bad_snap = tracking.create_snapshot(
            store, "sales-bad", [1, 1, 1, 1], [50, 50],
            pipeline_version="p", feature_version="f")
        run = tracking.run_training(store, "exp", "run-bad", "commit-1",
                                    bad_snap["snapshot_id"], params={"window": 2})
        tracking.rebuild_from_record(store, run)
        reg = registry_mod.Registry(store)
        reg.register("m", "v1", run)
        verdicts = reg.promotion_check("m", "v1")
        check("threshold criterion named when it alone fails",
              verdicts["threshold"][0] is False
              and verdicts["reproducibility"][0] is True
              and verdicts["lineage"][0] is True,
              verdicts["threshold"][1])
    finally:
        shutil.rmtree(root, ignore_errors=True)


def test_broken_lineage_detected():
    root, store, snap = fresh_store()
    try:
        # A run launched by hand: no data snapshot was ever recorded.
        run = tracking.run_training(store, "exp", "run-hand", "commit-1",
                                    snap["snapshot_id"], params={"window": 3})
        # Simulate the hand-launched record: erase the data link, as in
        # the lesson's broken-link case, then re-register from it.
        run["data_snapshot_id"] = None
        run["data_content_hash"] = None
        tracking._write_json(store.run_path("exp", "run-hand"), run)
        reg = registry_mod.Registry(store)
        reg.register("demand-forecast", "v9", run)
        chain, broken = registry_mod.lineage_query(store, reg,
                                                   "demand-forecast", "v9")
        print("lineage query on broken chain ->", broken)
        check("lineage query reports the break at run -> data snapshot",
              broken is not None and "run -> data snapshot" in broken
              and "never recorded" in broken, broken or "no break reported")
        verdicts = reg.promotion_check("demand-forecast", "v9")
        check("promotion check names lineage as failing on the broken chain",
              verdicts["lineage"][0] is False
              and "run -> data snapshot" in verdicts["lineage"][1])

        # Second break kind: snapshot file deleted after a good run.
        run2 = tracking.run_training(store, "exp", "run-2", "commit-1",
                                     snap["snapshot_id"], params={"window": 3})
        reg.register("demand-forecast", "v2", run2)
        os.remove(store.snapshot_path(snap["snapshot_id"]))
        _chain, broken2 = registry_mod.lineage_query(store, reg,
                                                     "demand-forecast", "v2")
        check("lineage query reports a missing snapshot file",
              broken2 is not None and "snapshot file missing" in broken2,
              broken2 or "no break reported")
    finally:
        shutil.rmtree(root, ignore_errors=True)


def main():
    test_reproducibility_property()
    test_crashed_run_recorded()
    test_promotion_refused_then_passes()
    test_each_criterion_named_when_failing()
    test_broken_lineage_detected()
    if FAILURES:
        print("\n%d FAILURE(S): %s" % (len(FAILURES), ", ".join(FAILURES)))
        return 1
    print("\nALL TESTS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
