"""Transformations for the fictional retailer demand system (original course code)."""
import math

def is_promotion_week(week, promo_weeks):
    """A week counts as a promotion week only if it is in the explicit promo set.

    The promotion-week case from the pack: a tidy-up that changed this
    definition silently changed a feature's meaning. Pinning it here,
    with a test, is the cure.
    """
    return week in set(promo_weeks)

def transform_row(row, promo_weeks=()):
    """One row -> feature dict. Contract: keys below, numeric values."""
    promo = 1 if (row.get("is_promo") or is_promotion_week(row.get("week"), promo_weeks)) else 0
    basket = row.get("basket_size")
    basket = 0.0 if basket is None else float(basket)
    return {
        "family": row["family"],
        "is_promo": promo,
        "basket_size": basket,
        "basket_log": math.log1p(basket),
        "units_sold": row.get("units_sold"),
    }

def transform_rows(rows, promo_weeks=()):
    return [transform_row(r, promo_weeks) for r in rows]
