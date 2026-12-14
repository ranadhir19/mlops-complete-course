"""Run the Capstone 1 reference solution end to end.

Validates the raw data, builds the forecast with the point-in-time
join, records the run, rebuilds from the record's inputs to prove
reproducibility, and registers the model only if every promotion
criterion passes. Prints the real output the walkthrough shows.
"""
import json, sys
sys.path.insert(0, ".")
from src.train import run
from src.registry import promotion_check

def main():
    artefact, record = run("data/sales_raw.csv", "data/promotions.csv")
    print("validation:", record["validation_report"])
    print("per-key:", json.dumps(record["per_key"], indent=2, sort_keys=True))
    print("metrics:", record["metrics"])
    _, rebuild = run("data/sales_raw.csv", "data/promotions.csv")
    ok, reasons = promotion_check(record, rebuild["artefact_hash"])
    if not ok:
        print("REGISTRATION REFUSED:", reasons)
        return 1
    registry_entry = {"name": "retailer-demand", "version": "1.0.0",
                      "stage": "production", "artefact_hash": record["artefact_hash"],
                      "run_record": record}
    with open("registry_entry.json", "w") as f:
        json.dump(registry_entry, f, indent=2)
    print("REGISTERED retailer-demand 1.0.0 -> production")
    print("artefact_hash:", record["artefact_hash"])
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
