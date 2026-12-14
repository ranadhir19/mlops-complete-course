"""Pipeline tests: validation catches bad rows into quarantine,
halts name their clause. Run: python3 tests/test_pipeline.py"""
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from reference_system.data.pipeline import HaltError, ingest_rows, load_schema, read_csv

BASE = Path(__file__).resolve().parents[1]
SCHEMA = load_schema(BASE / "reference_system/data/schemas/sales_schema.json")
AS_OF = date(2026, 1, 7)
FIELDS = SCHEMA["columns"]


def rows(*tuples):
    return [dict(zip(FIELDS, t)) for t in tuples]


def test_clean_fixture_accepted():
    fields, raw = read_csv(BASE / "reference_system/data/fixtures/clean_sales.csv")
    accepted, quarantined, summary = ingest_rows(fields, raw, SCHEMA, AS_OF)
    assert summary["arrived"] == 5 and summary["accepted"] == 5, summary
    assert quarantined == [] and summary["status"] == "accepted", summary
    print("PASS clean fixture: 5 arrived, 5 accepted, 0 rejected")


def test_bad_rows_go_to_quarantine_with_reasons():
    raw = rows(("S1", "bakery", "2026-01-06", "10"),
               ("S1", "dairy", "2026-01-06", "-4"),
               ("S1", "produce", "2026-01-06", "15"))
    accepted, quarantined, summary = ingest_rows(FIELDS, raw, SCHEMA, AS_OF)
    assert len(accepted) == 2, summary
    assert len(quarantined) == 1 and quarantined[0]["reason"] == "range:quantity", quarantined
    assert summary["rejected_by_reason"] == {"range:quantity": 1}, summary
    print("PASS bad row quarantined: negative quantity -> reason range:quantity, batch proceeded")


def test_duplicate_rejected_not_kept_last():
    raw = rows(("S1", "bakery", "2026-01-06", "10"),
               ("S1", "bakery", "2026-01-06", "99"),
               ("S1", "dairy", "2026-01-06", "5"))
    accepted, quarantined, summary = ingest_rows(FIELDS, raw, SCHEMA, AS_OF)
    assert [r["quantity"] for r in accepted] == [10, 5], accepted
    assert quarantined[0]["reason"] == "uniqueness:duplicate_key", quarantined
    print("PASS duplicate rejected: first copy kept (10), later copy (99) quarantined")


def test_high_rejection_rate_quarantines_batch():
    raw = rows(("S1", "bakery", "2026-01-06", "10"),
               ("S1", "dairy", "2026-01-06", "-1"),
               ("S1", "produce", "2026-01-06", "-2"),
               ("S9", "unknown", "2026-01-06", "5"))
    accepted, quarantined, summary = ingest_rows(FIELDS, raw, SCHEMA, AS_OF)
    assert summary["status"] == "quarantined" and accepted == [], summary
    print("PASS batch quarantine: 3/4 rejected crosses threshold -> whole batch held, none accepted")


def test_renamed_column_halts_naming_clause():
    bad_fields = ["store", "family", "date", "quantity"]
    try:
        ingest_rows(bad_fields, rows(("S1", "bakery", "2026-01-06", "10")), SCHEMA, AS_OF)
    except HaltError as exc:
        assert "schema.columns" in str(exc), exc
        print("PASS halt on renamed column:", exc)
        return
    raise AssertionError("renamed column did not halt")


def test_stale_feed_halts_naming_clause():
    raw = rows(("S1", "bakery", "2025-12-20", "10"))
    try:
        ingest_rows(FIELDS, raw, SCHEMA, AS_OF)
    except HaltError as exc:
        assert "freshness.newest" in str(exc), exc
        print("PASS halt on stale feed:", exc)
        return
    raise AssertionError("stale feed did not halt")


if __name__ == "__main__":
    test_clean_fixture_accepted()
    test_bad_rows_go_to_quarantine_with_reasons()
    test_duplicate_rejected_not_kept_last()
    test_high_rejection_rate_quarantines_batch()
    test_renamed_column_halts_naming_clause()
    test_stale_feed_halts_naming_clause()
    print("test_pipeline: ALL PASS")
