"""Exercise pipeline for the Part D audit -- a fictional community
pharmacy chain forecasting daily demand for seasonal lines, orders
placed two days ahead.

WARNING, BY DESIGN: this pipeline is complete and runnable, and it
contains exactly three silent doors (one at the boundary, one in a
transformation, one in time), plus one harmless weakness used as
the tutorial's worked example (a log line with inconsistent
rounding). Do not copy this file into the reference system.
Finding the doors is the exercise; see ../../exercise.md.
Original teaching code, standard library only.

Records are dicts: product, day (date), quantity, unit ('units'
or 'cases'; one case is twelve units). Promotion records are
dicts: day (date), available_at (date the plan became knowable).
"""
from datetime import timedelta


def ingest(records):
    """Accept dispensing records as they arrive."""
    accepted = []
    for r in records:
        # Checks that the expected keys exist -- and nothing else.
        if not all(k in r for k in ("product", "day", "quantity", "unit")):
            continue
        accepted.append(r)
    return accepted


def seven_day_demand(records, product, end_day):
    """Total demand over the last seven days for one product."""
    start = end_day - timedelta(days=6)
    total = 0
    for r in records:
        if r["product"] == product and start <= r["day"] <= end_day:
            total += r["quantity"]
    return total


def demand_feature_for_order(records, promotions, product, order_day):
    """Feature row for an order placed on order_day, for delivery
    two days later: recent demand plus a flag for a promotion
    planned on the delivery day."""
    delivery_day = order_day + timedelta(days=2)
    promo = any(p["day"] == delivery_day for p in promotions)
    return {
        "seven_day_demand": seven_day_demand(records, product, order_day),
        "promotion_on_delivery_day": promo,
    }


if __name__ == "__main__":
    from datetime import date
    sample = [
        {"product": "seasonal syrup", "day": date(2026, 2, 2), "quantity": 10, "unit": "units"},
        {"product": "seasonal syrup", "day": date(2026, 2, 3), "quantity": 12, "unit": "units"},
    ]
    accepted = ingest(sample)
    print("ingested:", len(accepted), "records")
    print("seven_day_demand:", seven_day_demand(accepted, "seasonal syrup", date(2026, 2, 3)))
