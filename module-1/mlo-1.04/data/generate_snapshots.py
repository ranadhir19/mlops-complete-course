"""Deterministic fixture generator (stdlib only).

Honest snapshot: three families in roughly equal shares.
Degraded snapshot: fresh records silently thinned to a tenth --
schema and ranges stay valid; only distribution assertions catch it.
Eval set: separate honest rows from the same invented process.
All data is invented for this fictional course system.
"""
import json, os, random

BASE = {"fresh": 50.0, "dry": 30.0, "household": 20.0}
FAMILIES = ["fresh", "dry", "household"]

def make_rows(n_per_family, seed, thin_fresh_to=None):
    rng = random.Random(seed)
    rows = []
    for fam in FAMILIES:
        n = n_per_family
        if thin_fresh_to is not None and fam == "fresh":
            n = thin_fresh_to
        for _ in range(n):
            promo = 1 if rng.random() < 0.25 else 0
            units = BASE[fam] + (10.0 if promo else 0.0) + rng.uniform(-3, 3)
            rows.append({"family": fam, "week": rng.randint(1, 52), "is_promo": promo,
                         "basket_size": round(rng.uniform(10, 40), 2),
                         "units_sold": round(units, 2)})
    rng.shuffle(rows)
    return rows

def main():
    here = os.path.dirname(os.path.abspath(__file__))
    honest = make_rows(100, seed=42)
    degraded = make_rows(100, seed=42, thin_fresh_to=10)
    eval_rows = make_rows(30, seed=99)
    for name, rows in [("honest_snapshot.json", honest), ("degraded_snapshot.json", degraded), ("eval_set.json", eval_rows)]:
        with open(os.path.join(here, name), "w") as f:
            json.dump({"rows": rows}, f, indent=1)
        print(name, len(rows))
    champion = {"kind": "per_family_mean", "family_means": dict(BASE), "promo_effect": 10.0, "seed": 0}
    with open(os.path.join(here, "champion.json"), "w") as f:
        json.dump(champion, f, indent=2)
    print("champion.json written")

if __name__ == "__main__":
    main()
