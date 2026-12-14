"""Validated ingestion for the fictional reference retailer.

Original teaching code for MLO 1.02. Standard library only.

Contract order (Part A): schema, ranges/allowed values, freshness,
volume, uniqueness. Responses: reject one record, quarantine a batch
whose rejection rate crosses the schema threshold, or halt the run
when the input as a whole is untrustworthy (schema change, stale
feed, empty/oversized batch). Halts raise HaltError naming the
contract clause.
"""
import csv
import json
from datetime import date, datetime
from pathlib import Path


class HaltError(RuntimeError):
    """The whole input is untrustworthy; the pipeline must stop."""


def load_schema(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _parse_row(row, schema):
    """Return a typed record or raise ValueError with a reason code."""
    rec = {}
    for col, kind in schema["types"].items():
        raw = row.get(col)
        if raw is None or str(raw).strip() == "":
            raise ValueError("missing_value:" + col)
        if kind == "int":
            try:
                rec[col] = int(raw)
            except (TypeError, ValueError):
                raise ValueError("bad_type:" + col)
        elif kind == "date":
            try:
                rec[col] = datetime.strptime(str(raw).strip(), "%Y-%m-%d").date()
            except ValueError:
                raise ValueError("bad_type:" + col)
        else:
            rec[col] = str(raw).strip()
    return rec


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        return reader.fieldnames, list(reader)


def ingest_rows(fieldnames, rows, schema, as_of, quarantine_path=None):
    """Validate raw string rows. Returns (accepted, quarantined, summary).

    accepted/quarantined are lists; quarantined items are dicts with
    'record' and 'reason'. On a halt, HaltError is raised and nothing
    is returned -- a halted run produces no downstream data at all.
    """
    # 1. Schema (halt): columns must match exactly, nothing dropped.
    if list(fieldnames or []) != schema["columns"]:
        raise HaltError(
            "HALT clause=schema.columns expected=%s got=%s"
            % (schema["columns"], list(fieldnames or [])))

    # 5 (checked early because it is a property of the batch). Volume (halt).
    if not (schema["volume"]["min_rows"] <= len(rows) <= schema["volume"]["max_rows"]):
        raise HaltError(
            "HALT clause=volume.rows arrived=%d band=%s"
            % (len(rows), schema["volume"]))

    accepted, quarantined, reasons = [], [], {}
    seen = set()

    def reject(raw, reason):
        quarantined.append({"record": raw, "reason": reason})
        reasons[reason] = reasons.get(reason, 0) + 1

    for row in rows:
        # 1b. Schema/types per record (reject).
        try:
            rec = _parse_row(row, schema)
        except ValueError as exc:
            reject(row, str(exc))
            continue
        # 2. Ranges and allowed values (reject).
        reason = None
        for col, allowed in schema.get("allowed_values", {}).items():
            if rec[col] not in allowed:
                reason = "allowed_values:" + col
        for col, band in schema.get("ranges", {}).items():
            if not (band["min"] <= rec[col] <= band["max"]):
                reason = "range:" + col
        if reason:
            reject(row, reason)
            continue
        # 5. Uniqueness (reject the later copy, never keep-last silently).
        key = tuple(rec[c] for c in schema["unique_key"])
        if key in seen:
            reject(row, "uniqueness:duplicate_key")
            continue
        seen.add(key)
        accepted.append(rec)

    # 3. Freshness (halt): newest accepted record must be recent enough.
    if accepted:
        newest = max(r["date"] for r in accepted)
        if (as_of - newest).days > schema["freshness"]["max_age_days"]:
            raise HaltError(
                "HALT clause=freshness.newest newest=%s as_of=%s max_age_days=%d"
                % (newest.isoformat(), as_of.isoformat(),
                   schema["freshness"]["max_age_days"]))
    else:
        newest = None

    # Quarantine: too many rejections means the batch is not trusted,
    # even though each bad record was individually identified.
    arrived = len(rows)
    status = "accepted"
    if arrived and len(quarantined) / arrived > schema["quarantine_threshold"]:
        status = "quarantined"
        quarantined = quarantined + [{"record": r, "reason": "batch_quarantined"}
                                      for r in accepted]
        accepted = []

    if quarantine_path and quarantined:
        Path(quarantine_path).write_text(
            "".join(json.dumps(q, default=str) + "\n" for q in quarantined),
            encoding="utf-8")

    summary = {
        "arrived": arrived,
        "accepted": len(accepted),
        "rejected": sum(reasons.values()),
        "rejected_by_reason": reasons,
        "freshness_newest": newest.isoformat() if newest else None,
        "status": status,
        "schema_version": schema["schema_version"],
    }
    return accepted, quarantined, summary


def run_pipeline(csv_path, schema_path, as_of, quarantine_path=None):
    schema = load_schema(schema_path)
    fieldnames, rows = read_csv(csv_path)
    accepted, quarantined, summary = ingest_rows(
        fieldnames, rows, schema, as_of, quarantine_path)
    print("run summary: arrived=%(arrived)d accepted=%(accepted)d "
          "rejected=%(rejected)d rejected_by_reason=%(rejected_by_reason)s "
          "freshness_newest=%(freshness_newest)s status=%(status)s "
          "schema_version=%(schema_version)s" % summary)
    return accepted, quarantined, summary


if __name__ == "__main__":
    import sys
    base = Path(__file__).parent
    as_of = date(2026, 1, 7)
    try:
        run_pipeline(sys.argv[1] if len(sys.argv) > 1 else base / "fixtures" / "clean_sales.csv",
                     base / "schemas" / "sales_schema.json", as_of,
                     base / "fixtures" / "quarantine.jsonl")
    except HaltError as exc:
        print(str(exc))
        raise SystemExit(2)
