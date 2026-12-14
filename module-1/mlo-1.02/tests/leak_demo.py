"""Standalone leak demonstration for the Part C on-screen beat.

Runs the point-in-time assertion with the time rule REMOVED.
Expected behaviour: the assertion fails and this script exits 1,
because the naive join returns the planted future value (999)
for a decision made before that value was knowable.
Run: python3 tests/leak_demo.py   (exit 1 is the correct result)
"""
import sys
import tempfile
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from reference_system.features import store as feature_store
from reference_system.features.readers import point_in_time_join

ENTITY = "S1|bakery"

with tempfile.TemporaryDirectory() as td:
    path = Path(td) / "store.jsonl"
    feature_store.write_value(path, "sales_total_7d", ENTITY, 100,
                              date(2025, 12, 30), date(2026, 1, 5), date(2026, 1, 6))
    feature_store.write_value(path, "sales_total_7d", ENTITY, 999,
                              date(2025, 12, 30), date(2026, 1, 5), date(2026, 1, 13))
    entries = feature_store.read_all(path)
    naive = point_in_time_join(entries, ENTITY, date(2026, 1, 12),
                               enforce_time_rule=False)
    print("naive join at decision 2026-01-12 ->", naive)
    assert naive["sales_total_7d"] == 100, (
        "LEAK: naive join returned %s for 2026-01-12; the value "
        "knowable then was 100 (999 only became knowable 2026-01-13)"
        % naive["sales_total_7d"])
    print("no leak (unexpected)")
