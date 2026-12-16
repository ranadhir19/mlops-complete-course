"""Drift metrics for MLO 3.01: TVD, PSI and window means.

Implements exactly the Whiteboard's method: demand is binned into
five bins with midpoints 10/30/50/70/90; shares are compared
between a frozen reference window and a current window.
"""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
EPS = 1e-6


def load_config():
    return json.loads((HERE / "drift.json").read_text())


def total_variation_distance(ref, cur):
    return 0.5 * sum(abs(c - r) for r, c in zip(ref, cur))


def population_stability_index(ref, cur):
    total = 0.0
    for r, c in zip(ref, cur):
        r = max(r, EPS)
        c = max(c, EPS)
        total += (c - r) * math.log(c / r)
    return total


def window_mean(shares, midpoints):
    return sum(s * m for s, m in zip(shares, midpoints))


def drift_report(ref=None, cur=None):
    cfg = load_config()
    ref = ref if ref is not None else cfg["reference_shares"]
    cur = cur if cur is not None else cfg["current_shares"]
    return {
        "reference_mean": round(window_mean(ref, cfg["midpoints"]), 4),
        "current_mean": round(window_mean(cur, cfg["midpoints"]), 4),
        "tvd": round(total_variation_distance(ref, cur), 4),
        "psi": round(population_stability_index(ref, cur), 3),
    }


if __name__ == "__main__":
    print(json.dumps(drift_report(), indent=2))
