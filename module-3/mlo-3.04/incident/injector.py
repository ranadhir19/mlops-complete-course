"""Drift injector for MLO 3.04: produces the shifted input
stream shaped on the Whiteboard's worked example. The injector
never writes to the detection path; the runner owns the record."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load_config():
    return json.loads((HERE / "game_day.json").read_text())


def shifted_counts(n, shares=None):
    """Deterministic allocation of n requests across the bins."""
    shares = shares if shares is not None else load_config()["incident_shares"]
    counts = [int(round(s * n)) for s in shares]
    counts[0] += n - sum(counts)
    return counts


def shares_of(counts):
    total = sum(counts)
    return [c / total for c in counts]
