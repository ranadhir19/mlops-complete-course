"""Feature definitions: each feature defined ONCE, as a tested pure
function of validated records. Both readers import this module, so
training and scoring cannot drift into two implementations.
Original teaching code for MLO 1.02. Standard library only.
"""
from datetime import timedelta


def sales_total_last_n_days(records, store_id, family, end_date, n):
    """Sum quantity over the inclusive window end_date-(n-1) .. end_date.
    A store/family with no history in the window honestly returns 0."""
    start = end_date - timedelta(days=n - 1)
    return sum(r["quantity"] for r in records
               if r["store_id"] == store_id and r["family"] == family
               and start <= r["date"] <= end_date)


def sales_total_7d(records, store_id, family, end_date):
    return sales_total_last_n_days(records, store_id, family, end_date, 7)


def sales_total_28d(records, store_id, family, end_date):
    return sales_total_last_n_days(records, store_id, family, end_date, 28)


def days_since_last_promotion(promotions, as_of):
    """Days since the most recent promotion day on or before as_of.
    A same-day promotion returns 0. No past promotion returns None."""
    past = [p["date"] for p in promotions if p["date"] <= as_of]
    if not past:
        return None
    return (as_of - max(past)).days


def planned_promotion_flag(promotions, target_date, known_at):
    """True when a promotion is planned for target_date AND that plan
    was knowable at known_at (its available_at is not after known_at).
    A promotion record without available_at is treated as knowable
    only from its own date -- never earlier."""
    for p in promotions:
        if p["date"] != target_date:
            continue
        available = p.get("available_at", p["date"])
        if available <= known_at:
            return True
    return False


def distance_to_next_holiday(holidays, as_of):
    """Days from as_of to the next holiday on or after as_of.
    Holidays are data: if a holiday moves, the new date is what
    counts. No future holiday returns None."""
    future = [h for h in holidays if h >= as_of]
    if not future:
        return None
    return (min(future) - as_of).days


FEATURE_NAMES = ("sales_total_7d", "sales_total_28d",
                 "days_since_last_promotion", "planned_promotion_flag",
                 "distance_to_next_holiday")


def compute_features(records, promotions, holidays, store_id, family,
                     period_end, known_at):
    """The single computation both readers materialise from.
    Returns {feature_name: value} for one entity at one period end,
    using only information knowable at known_at for the flag."""
    return {
        "sales_total_7d": sales_total_7d(records, store_id, family, period_end),
        "sales_total_28d": sales_total_28d(records, store_id, family, period_end),
        "days_since_last_promotion": days_since_last_promotion(promotions, period_end),
        "planned_promotion_flag": planned_promotion_flag(promotions, period_end, known_at),
        "distance_to_next_holiday": distance_to_next_holiday(holidays, period_end),
    }
