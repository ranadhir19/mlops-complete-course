import sys
sys.path.insert(0, ".")
from src.validate_data import load_sales
from src.features import load_promotions, pit_uplift
from src.train import run
from src.registry import promotion_check

def test_validation_quarantines_planted_faults():
    _, report = load_sales("data/sales_raw.csv")
    assert report["duplicates_removed"] == 1, report
    assert report["quarantined"] == 1, report

def test_pit_join_excludes_future_revision():
    promos = load_promotions("data/promotions.csv")
    # decision at start of week 8: revision 2 (available week 9) invisible
    assert pit_uplift(promos, "S1", "fresh", 8, 7) == 5
    # a week later it becomes the knowable value
    assert pit_uplift(promos, "S1", "fresh", 8, 9) == 45

def test_rebuild_is_reproducible():
    _, r1 = run("data/sales_raw.csv", "data/promotions.csv")
    _, r2 = run("data/sales_raw.csv", "data/promotions.csv")
    assert r1["artefact_hash"] == r2["artefact_hash"]

def test_gate_refuses_on_slice_failure():
    _, record = run("data/sales_raw.csv", "data/promotions.csv")
    degraded = dict(record, metrics=dict(record["metrics"], mae_fresh=12.5))
    ok, reasons = promotion_check(degraded, degraded["artefact_hash"])
    assert not ok and any("fresh-slice" in r for r in reasons)

def test_gate_refuses_on_missing_lineage():
    _, record = run("data/sales_raw.csv", "data/promotions.csv")
    broken = dict(record, data_hash_sales="")
    ok, reasons = promotion_check(broken, broken["artefact_hash"])
    assert not ok and any("lineage" in r for r in reasons)

if __name__ == "__main__":
    for name, fn in sorted(list(globals().items())):
        if name.startswith("test_"):
            fn(); print("PASS", name)
