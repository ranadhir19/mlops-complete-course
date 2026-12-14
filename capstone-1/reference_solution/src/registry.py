"""Minimal registry with evidence-enforcing promotion (MLO 1.03)
and an evaluation gate (MLO 1.04). Promotion is conjunctive:
every criterion must pass, from records alone.
"""
CRITERIA = {"mae_overall_max": 6.0, "mae_fresh_max": 6.0}

def promotion_check(record, rebuild_hash):
    reasons = []
    m = record["metrics"]
    if m["mae_overall"] > CRITERIA["mae_overall_max"]:
        reasons.append(f"overall MAE {m['mae_overall']} above {CRITERIA['mae_overall_max']}")
    if m["mae_fresh"] > CRITERIA["mae_fresh_max"]:
        reasons.append(f"fresh-slice MAE {m['mae_fresh']} above {CRITERIA['mae_fresh_max']}")
    for field in ("code_version", "data_hash_sales", "data_hash_promotions",
                  "parameters", "artefact_hash"):
        if not record.get(field):
            reasons.append(f"lineage incomplete: missing {field}")
    if rebuild_hash != record["artefact_hash"]:
        reasons.append("rebuild check failed: rebuilt artefact hash differs")
    return (not reasons), reasons
