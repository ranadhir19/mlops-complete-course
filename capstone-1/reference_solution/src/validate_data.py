"""Boundary validation for the raw sales file (MLO 1.02 pattern).

Rules: exact duplicate rows are removed and counted; rows with
negative units are quarantined and counted; any other schema
violation halts. Nothing invalid reaches training silently.
"""
import csv

def load_sales(path):
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    clean, quarantined, seen = [], [], set()
    duplicates = 0
    for r in rows:
        key = (r["store"], r["family"], r["week"], r["units"])
        if key in seen:
            duplicates += 1
            continue
        seen.add(key)
        units = int(r["units"])
        if units < 0:
            quarantined.append(r)
            continue
        clean.append({"store": r["store"], "family": r["family"],
                      "week": int(r["week"]), "units": units})
    report = {"rows_in": len(rows), "rows_clean": len(clean),
              "duplicates_removed": duplicates,
              "quarantined": len(quarantined)}
    return clean, report
