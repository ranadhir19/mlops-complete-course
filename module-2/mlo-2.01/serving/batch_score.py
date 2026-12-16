"""Batch scorer: the batch form of the same contract.

Reads a questions file (one row per store and family, in the
contract's field names; recent_units joined with semicolons), scores
every row through the one predict path, and writes an answers file
where every row carries the forecast, the model version and the
run's date. A malformed row is refused into a separate errors file
with its field named; the run neither silently skips it nor aborts
the honest rows.
"""
import csv
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from serving.predict import ContractError, load_bundle, predict  # noqa: E402

TOPIC = Path(__file__).resolve().parent.parent


def parse_row(row):
    record = {"store": row.get("store", ""), "family": row.get("family", "")}
    raw_units = row.get("recent_units", "")
    try:
        record["recent_units"] = [float(v) for v in raw_units.split(";") if v != ""]
    except ValueError:
        record["recent_units"] = raw_units
    try:
        record["promotion_uplift"] = float(row.get("promotion_uplift", ""))
    except ValueError:
        record["promotion_uplift"] = row.get("promotion_uplift", "")
    return record


def score(questions_path, answers_path, errors_path, bundle_dir):
    bundle = load_bundle(bundle_dir)
    run_date = date.today().isoformat()
    answered, refused = 0, 0
    with open(questions_path, newline="") as fin, \
            open(answers_path, "w", newline="") as fans, \
            open(errors_path, "w", newline="") as ferr:
        reader = csv.DictReader(fin)
        aw = csv.writer(fans)
        aw.writerow(["store", "family", "forecast", "model_version", "run_date"])
        ew = csv.writer(ferr)
        ew.writerow(["row", "field", "error"])
        for line_no, row in enumerate(reader, start=2):
            record = parse_row(row)
            try:
                result = predict(bundle, record)
            except ContractError as exc:
                ew.writerow([line_no, exc.field, str(exc)])
                refused += 1
                continue
            aw.writerow([record["store"], record["family"],
                         result["forecast"], result["model_version"], run_date])
            answered += 1
    print(f"batch: {answered} answered, {refused} refused into errors file")
    return answered, refused


if __name__ == "__main__":
    score(TOPIC / "data" / "questions.csv", TOPIC / "answers.csv",
          TOPIC / "errors.csv", TOPIC / "bundle")
