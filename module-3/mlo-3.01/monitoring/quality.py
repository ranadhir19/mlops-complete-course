"""Data-quality runner for MLO 3.01.

Runs the contract in quality.json against an arriving batch (CSV
with columns row_id, timestamp_hour, category, units). A batch
that fails any check is quarantined and every fault is named.
"""
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load_contract():
    return json.loads((HERE / "quality.json").read_text())


def run_quality(batch_path, contract=None):
    contract = contract or load_contract()
    rows = list(csv.DictReader(Path(batch_path).open()))
    faults = []
    seen = set()
    for row in rows:
        rid = row["row_id"]
        if rid in seen:
            faults.append(f"duplicate row_id {rid}")
        seen.add(rid)
        units = int(row["units"])
        if units < contract["units_min"] or units > contract["units_max"]:
            faults.append(
                f"row {rid}: units {units} outside "
                f"[{contract['units_min']}, {contract['units_max']}]"
            )
        if row["category"] not in contract["categories"]:
            faults.append(f"row {rid}: unseen category {row['category']}")
        if int(row["timestamp_hour"]) < contract["freshest_allowed_hour"]:
            faults.append(
                f"row {rid}: stale timestamp hour "
                f"{row['timestamp_hour']} (feed must be at hour "
                f"{contract['freshest_allowed_hour']} or later)"
            )
    if len(rows) < contract["min_rows"]:
        faults.append(
            f"completeness: {len(rows)} rows below minimum "
            f"{contract['min_rows']}"
        )
    return {
        "batch": Path(batch_path).name,
        "rows": len(rows),
        "faults": faults,
        "decision": "QUARANTINE" if faults else "ACCEPT",
        "owner": contract["owner"],
    }


if __name__ == "__main__":
    import sys
    print(json.dumps(run_quality(sys.argv[1]), indent=2))
