"""Transformation tests, including the ugly cases from Part A.
Run: python3 tests/test_transformations.py"""
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from reference_system.features import definitions as d


def rec(store, family, day, qty):
    return {"store_id": store, "family": family, "date": day, "quantity": qty}


def test_windows_and_no_history():
    end = date(2026, 1, 28)
    records = [rec("S1", "bakery", date(2026, 1, 28), 5),
               rec("S1", "bakery", date(2026, 1, 22), 7),
               rec("S1", "bakery", date(2026, 1, 21), 100),
               rec("S1", "bakery", date(2026, 1, 1), 3),
               rec("S2", "bakery", date(2026, 1, 28), 999)]
    assert d.sales_total_7d(records, "S1", "bakery", end) == 12   # 5 + 7, not the day-21 row
    assert d.sales_total_28d(records, "S1", "bakery", end) == 115  # 12 + 100 + 3
    assert d.sales_total_7d(records, "S9", "bakery", end) == 0     # no-history store
    print("PASS windows: 7d=12, 28d=115, no-history store=0")


def test_same_day_promotion_and_none():
    promos = [{"date": date(2026, 1, 10)}, {"date": date(2026, 1, 3)}]
    assert d.days_since_last_promotion(promos, date(2026, 1, 10)) == 0  # same-day promo
    assert d.days_since_last_promotion(promos, date(2026, 1, 12)) == 2
    assert d.days_since_last_promotion(promos, date(2026, 1, 2)) is None
    print("PASS promotions: same-day=0, two days later=2, before any=None")


def test_moved_holiday():
    before = [date(2026, 1, 20)]
    moved = [date(2026, 1, 27)]  # the holiday moved a week later
    assert d.distance_to_next_holiday(before, date(2026, 1, 12)) == 8
    assert d.distance_to_next_holiday(moved, date(2026, 1, 12)) == 15
    assert d.distance_to_next_holiday(moved, date(2026, 2, 1)) is None
    print("PASS moved holiday: distance follows the new date (8 -> 15), none after=None")


def test_promotion_flag_respects_knowability():
    promos = [{"date": date(2026, 1, 19), "available_at": date(2026, 1, 12)}]
    assert d.planned_promotion_flag(promos, date(2026, 1, 19), known_at=date(2026, 1, 12)) is True
    assert d.planned_promotion_flag(promos, date(2026, 1, 19), known_at=date(2026, 1, 11)) is False
    print("PASS promotion flag: knowable on 2026-01-12, not knowable on 2026-01-11")


if __name__ == "__main__":
    test_windows_and_no_history()
    test_same_day_promotion_and_none()
    test_moved_holiday()
    test_promotion_flag_respects_knowability()
    print("test_transformations: ALL PASS")
