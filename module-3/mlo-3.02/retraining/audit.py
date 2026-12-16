"""Label-selection audit for MLO 3.02 (the loop-poisoning guard).

Compares the retraining set's labelled rows against the serving
population: every prediction range must be represented among the
labelled rows, and a score-independent exploration sample must
exist. On failure the pipeline halts with the failing check named.
"""
RANGES = ["low (score below 40)", "mid (score 40-69)", "high (score 70+)"]
MIN_EXPLORATION_SHARE = 0.05


def _ranged(score):
    if score < 40:
        return RANGES[0]
    if score < 70:
        return RANGES[1]
    return RANGES[2]


def audit_labels(rows):
    """rows: dicts with score, labelled (bool), exploration (bool)."""
    labelled = [r for r in rows if r["labelled"]]
    represented = {_ranged(r["score"]) for r in labelled}
    missing = [r for r in RANGES if r not in represented]
    exploration = [r for r in labelled if r.get("exploration")]
    share = len(exploration) / len(labelled) if labelled else 0.0
    failures = []
    if missing:
        failures.append(
            "labelled set misses prediction ranges: " + ", ".join(missing))
    if share < MIN_EXPLORATION_SHARE:
        failures.append(
            f"score-independent exploration sample share {share:.3f} "
            f"below the stated minimum {MIN_EXPLORATION_SHARE}")
    return {"labelled_rows": len(labelled),
            "represented_ranges": sorted(represented),
            "missing_ranges": missing,
            "exploration_share": round(share, 3),
            "failures": failures,
            "decision": "HALT" if failures else "PASS"}
