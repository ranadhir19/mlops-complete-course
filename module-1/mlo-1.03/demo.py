"""Runnable demonstration of the MLO 1.03 Coding Session beats.

Run: python3 demo.py
Shows, with real output: three sibling runs, one crashed run, a
registration, a promotion REFUSED for missing rebuild evidence, a
rebuild from the record alone, the promotion passing, and a lineage
query. Standard library only.
"""
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import registry as registry_mod  # noqa: E402
import tracking  # noqa: E402


def main():
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "_demo_store")
    if os.path.exists(root):
        shutil.rmtree(root)
    store = tracking.Store(root)
    snap = tracking.create_snapshot(
        store, "sales-2026-w02", [10, 12, 11, 13, 12, 14, 13],
        [13, 13, 13], pipeline_version="pipe-1.02.3",
        feature_version="feat-1.02.2")
    print("snapshot:", snap["snapshot_id"], "hash:", snap["content_hash"][:16])

    runs = []
    for i, window in enumerate((2, 3, 4), start=1):
        rec = tracking.run_training(store, "window-study", "run-%d" % i,
                                    "commit-9f31c2", snap["snapshot_id"],
                                    params={"window": window})
        runs.append(rec)
        print("run-%d window=%d score=%.6f artefact=%s"
              % (i, window, rec["metrics"]["score"], rec["artefact_hash"][:16]))

    crashed = tracking.run_training(store, "window-study", "run-crash",
                                    "commit-9f31c2", snap["snapshot_id"],
                                    params={"window": 3}, simulate_crash=True)
    print("crashed run recorded: status=%s error=%s"
          % (crashed["status"], crashed["error"]))

    reg = registry_mod.Registry(store)
    best = max(runs, key=lambda r: r["metrics"]["score"])
    reg.register("demand-forecast", "v1", best)
    reg.transition("demand-forecast", "v1", "staging")
    print("registered demand-forecast v1 from %s; stage=staging" % best["run_id"])

    print("promotion check BEFORE rebuild:")
    print(registry_mod.format_verdicts(reg.promotion_check("demand-forecast", "v1")))
    try:
        reg.transition("demand-forecast", "v1", "production")
        print("ERROR: promotion should have been refused")
        return 1
    except registry_mod.RefusalError as exc:
        print("PROMOTION REFUSED:", exc)

    evidence = tracking.rebuild_from_record(store, best)
    print("rebuild evidence: hash_match=%s metric_delta=%.6f"
          % (evidence["hash_match"], evidence["metric_delta"]))
    print("promotion check AFTER rebuild:")
    print(registry_mod.format_verdicts(reg.promotion_check("demand-forecast", "v1")))
    reg.transition("demand-forecast", "v1", "production")
    print("PROMOTED: demand-forecast v1 is now production")

    chain, broken = registry_mod.lineage_query(store, reg, "demand-forecast", "v1")
    print("lineage broken:", broken)
    for key in ("model", "run_id", "data_snapshot_id", "code_version",
                "pipeline_version", "feature_version"):
        print("  %s = %s" % (key, chain.get(key)))
    print("  params = %s" % chain.get("params"))
    print("  metrics = %s" % chain.get("metrics"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
