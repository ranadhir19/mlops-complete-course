"""The scripted production month, as data.

Thirty days at a stated baseline of 60,000 requests a day.
Events (sealed in the brief until the month ends): drift from
day 10 (demand shares move to the MLO 3.01 current window), a
4.5-hour feed outage on day 18, and doubled volume for the
final seven days. All figures are stated design settings for
the fictional reference system; costs reuse the MLO 2.04
illustrative month, labelled illustrative.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent

REFERENCE_SHARES = [0.40, 0.30, 0.15, 0.10, 0.05]
DRIFT_SHARES = [0.28, 0.27, 0.20, 0.15, 0.10]
MIDPOINTS = [10, 30, 50, 70, 90]


def load_month():
    return json.loads((HERE / "month.json").read_text())


def build_month():
    cfg = load_month()
    days = []
    for day in range(1, 31):
        requests = cfg["baseline_requests_per_day"]
        if day > 30 - cfg["spike_days"]:
            requests *= cfg["spike_multiplier"]
        days.append({
            "day": day,
            "requests": requests,
            "shares": DRIFT_SHARES if day >= cfg["drift_from_day"]
            else REFERENCE_SHARES,
            "feed_gap_hours": cfg["outage_hours"] if day == cfg["outage_day"]
            else 0.0,
            "labels_arrived": day >= cfg["drift_from_day"] + 4,
            "overall_mae": cfg["drift_overall_mae"] if day >= cfg["drift_from_day"] + 4
            else cfg["baseline_overall_mae"],
            "fresh_food_mae": cfg["drift_fresh_mae"] if day >= cfg["drift_from_day"] + 4
            else cfg["baseline_fresh_mae"],
        })
    return days
