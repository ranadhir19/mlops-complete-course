"""Point-in-time join test -- the centrepiece of MLO 1.02.

A promotion revision for the week ending 2026-01-05 first became
knowable on 2026-01-06 (value 100). A corrected revision became
knowable only on 2026-01-13 (value 999). For a decision made on
2026-01-12, the honest answer is 100. The naive join (time rule
removed) returns 999 -- a value from the decision's future -- so
the point-in-time assertion FAILS under the naive join and PASSES
with the rule. Both outcomes are asserted here, so this file exits
0 only if the leak is real under the naive join AND closed by the
rule. Run: python3 tests/test_point_in_time.py
See also tests/leak_demo.py, which runs the assertion in naive
mode alone and exits 1, exactly as it does on screen in Part C.
"""
import sys
import tempfile
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from reference_system.features import store as feature_store
from reference_system.features.readers import (
    BatchScoringReader, OfflineReader, point_in_time_join)

ENTITY = "S1|bakery"
DECISION = date(2026, 1, 12)  # the middle Monday


def build_store(path):
    feature_store.write_value(path, "sales_total_7d", ENTITY, 100,
                              period_start=date(2025, 12, 30),
                              period_end=date(2026, 1, 5),
                              available_at=date(2026, 1, 6))
    # Planted future: a revision of the SAME period, knowable later.
    feature_store.write_value(path, "sales_total_7d", ENTITY, 999,
                              period_start=date(2025, 12, 30),
                              period_end=date(2026, 1, 5),
                              available_at=date(2026, 1, 13))
    return feature_store.read_all(path)


def test_naive_join_leaks_and_would_fail():
    with tempfile.TemporaryDirectory() as td:
        entries = build_store(Path(td) / "store.jsonl")
        naive = point_in_time_join(entries, ENTITY, DECISION,
                                   enforce_time_rule=False)
        print("naive join (time rule REMOVED) at 2026-01-12 ->", naive)
        try:
            assert naive["sales_total_7d"] == 100, (
                "point-in-time assertion FAILED under naive join: "
                "got %s, decision-time-honest value is 100"
                % naive["sales_total_7d"])
            raise SystemExit("ERROR: naive join did not leak; test is vacuous")
        except AssertionError as exc:
            print("EXPECTED FAILURE demonstrated:", exc)


def test_point_in_time_join_excludes_future():
    with tempfile.TemporaryDirectory() as td:
        path = Path(td) / "store.jsonl"
        build_store(path)
        offline = OfflineReader(path).build_training_examples(
            ENTITY, [date(2026, 1, 5), DECISION, date(2026, 1, 19)])
        print("offline examples ->", offline)
        by_time = {e["decision_time"]: e["features"] for e in offline}
        assert by_time["2026-01-12"]["sales_total_7d"] == 100, by_time
        # After the revision became knowable, the same period reads 999.
        assert by_time["2026-01-19"]["sales_total_7d"] == 999, by_time
        batch = BatchScoringReader(path).build_next_row(ENTITY, DECISION)
        assert batch["features"] == by_time["2026-01-12"], batch
        print("PASS point-in-time join: middle decision unchanged (100), "
              "later decision sees the revision (999), "
              "offline and batch readers agree")


if __name__ == "__main__":
    test_naive_join_leaks_and_would_fail()
    test_point_in_time_join_excludes_future()
    print("test_point_in_time: ALL PASS")
