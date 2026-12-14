"""The provided 'notebook model', exported as one flat script.

This is the starting point for Capstone 1. It trains, after a
fashion, and it prints a number. It is NOT production-shaped:
it reads the raw file without validating it, it joins the
promotion table by taking the newest revision it can see
anywhere in the file (including revisions that were not yet
available when the forecast had to be made), and it overwrites
an unversioned model file with no run record, so nobody can
rebuild or audit what it produced. Your capstone task is to
rebuild this as engineering. See ../brief.md.
"""
import csv, json, statistics

def load(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))

sales = load("data/sales_raw.csv")
promos = load("data/promotions.csv")

# newest revision anywhere in the file, whatever its availability
uplift = {}
for p in promos:
    key = (p["store"], p["family"], int(p["week"]))
    if key not in uplift or int(p["revision"]) > uplift[key][0]:
        uplift[key] = (int(p["revision"]), int(p["uplift"]))

groups = {}
for r in sales:
    groups.setdefault((r["store"], r["family"]), []).append((int(r["week"]), int(r["units"])))

preds, errors = {}, []
for key, series in sorted(groups.items()):
    train = [u for w, u in series if 4 <= w <= 7]
    actual = [u for w, u in series if w == 8][0]
    forecast = statistics.mean(train) + uplift.get((key[0], key[1], 8), (0, 0))[1]
    preds[f"{key[0]}|{key[1]}"] = round(forecast, 2)
    errors.append(abs(forecast - actual))

with open("model.json", "w") as f:
    json.dump(preds, f, indent=2)
print("forecasts:", preds)
print("MAE (notebook, unvalidated, leaking join):", round(statistics.mean(errors), 3))
