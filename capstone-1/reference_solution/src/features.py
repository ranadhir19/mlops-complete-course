"""Point-in-time promotion join (MLO 1.02 pattern).

The forecast for week W is decided at the start of week W, so it
may only use a promotion revision whose available_week is at or
before W - 1. A revision that arrives later is invisible, however
large it is.
"""
import csv

def load_promotions(path):
    with open(path, newline="") as f:
        return [{"store": r["store"], "family": r["family"],
                 "week": int(r["week"]), "uplift": int(r["uplift"]),
                 "revision": int(r["revision"]),
                 "available_week": int(r["available_week"])}
                for r in csv.DictReader(f)]

def pit_uplift(promos, store, family, week, decision_week):
    candidates = [p for p in promos
                  if p["store"] == store and p["family"] == family
                  and p["week"] == week
                  and p["available_week"] <= decision_week]
    if not candidates:
        return 0
    return max(candidates, key=lambda p: p["revision"])["uplift"]
