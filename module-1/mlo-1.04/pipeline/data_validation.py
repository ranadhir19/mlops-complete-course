"""Data tests in three kinds: schema, ranges, distributions."""
import json, collections

def load_snapshot(path):
    with open(path) as f:
        data = json.load(f)
    return data["rows"] if isinstance(data, dict) else data

def validate_snapshot(rows, gates):
    """Return report dict: {passed, assertions:[{kind,name,measured,bound,passed}]}"""
    cfg = gates["data_tests"]
    assertions = []
    def add(kind, name, measured, bound, passed):
        assertions.append({"kind": kind, "name": name, "measured": measured, "bound": bound, "passed": bool(passed)})
    # schema
    required = cfg["required_fields"]
    bad = sum(1 for r in rows if any(k not in r for k in required))
    add("schema", "all_rows_have_required_fields", bad, 0, bad == 0)
    bad_types = sum(1 for r in rows if r.get("family") not in cfg["allowed_families"])
    add("schema", "family_in_allowed_set", bad_types, 0, bad_types == 0)
    add("schema", "snapshot_non_empty", len(rows), ">=1", len(rows) > 0)
    # ranges (ignore missing units_sold for range, counted in distribution missing)
    for field, (lo, hi) in cfg["ranges"].items():
        vals = [r[field] for r in rows if r.get(field) is not None]
        out = sum(1 for v in vals if not (lo <= v <= hi))
        add("range", f"{field}_within_{lo}_{hi}", out, 0, out == 0)
    # distributions
    n = len(rows) or 1
    promo_share = sum(1 for r in rows if r.get("is_promo")) / n
    lo, hi = cfg["distribution"]["promo_share"]
    add("distribution", "promo_share", round(promo_share, 4), [lo, hi], lo <= promo_share <= hi)
    missing = sum(1 for r in rows if r.get("units_sold") is None) / n
    add("distribution", "missing_fraction", round(missing, 4), cfg["distribution"]["missing_fraction_max"], missing <= cfg["distribution"]["missing_fraction_max"])
    baskets = [r["basket_size"] for r in rows if r.get("basket_size") is not None]
    mean_basket = sum(baskets) / len(baskets) if baskets else 0.0
    lo, hi = cfg["distribution"]["basket_size_mean"]
    add("distribution", "basket_size_mean", round(mean_basket, 4), [lo, hi], lo <= mean_basket <= hi)
    counts = collections.Counter(r.get("family") for r in rows)
    for fam in cfg["allowed_families"]:
        share = counts.get(fam, 0) / n
        add("distribution", f"family_share_{fam}", round(share, 4),
            [cfg["distribution"]["family_share_min"], cfg["distribution"]["family_share_max"]],
            cfg["distribution"]["family_share_min"] <= share <= cfg["distribution"]["family_share_max"])
    return {"passed": all(a["passed"] for a in assertions), "assertions": assertions, "row_count": len(rows)}
