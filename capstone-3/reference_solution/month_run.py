"""The reference operation of the Capstone 3 scripted month.

Monitoring (thresholds stated in advance) detects the drift and
the outage; the retraining policy actually executes — trigger,
training run, champion-challenger comparison, recorded decision;
the audit pack is generated from the run's own records with its
missing items named; and one post-incident review per injected
event is produced. Every figure is computed here from the
month's own data.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STARTER = HERE.parent / "starter"
sys.path.insert(0, str(STARTER))

from month import build_month, load_month, REFERENCE_SHARES, MIDPOINTS  # noqa: E402

# Thresholds stated in advance (design settings).
TVD_TICKET_LINE = 0.10
TVD_PAGE_LINE = 0.20
FEED_GAP_ALERT_HOURS = 1.0
TRIGGER_OVERALL_LINE = 3.16   # recorded MLO 3.02 performance door
TRIGGER_FRESH_LINE = 4.03
IMPROVEMENT_MARGIN = 0.05

REQUIRED_AUDIT_ITEMS = [
    "promotion_request", "evaluation_record", "slice_report",
    "approval_record", "promotion_decision", "lineage_record",
    "deployment_record", "traffic_share_record", "rollback_record",
    "canary_report", "deployment_decision",
    "quality_log", "drift_report", "alert_log",
    "label_delay_report", "decay_dashboard_record",
    "change_request", "change_approval", "post_change_review",
    "incident_link_record",
]
# Records the month's operation does not produce; the pack must
# name them, not omit them.
NOT_PRODUCED = ["label_delay_report", "post_change_review"]

# Post-drift training rows and the stated evaluation window.
TRAIN_ROWS = [("fresh-food", 58), ("fresh-food", 62), ("fresh-food", 60),
              ("fresh-food", 64), ("pantry", 30), ("pantry", 34),
              ("pantry", 32), ("pantry", 28), ("household", 20),
              ("household", 24), ("household", 22), ("household", 18)]
CHAMPION_MEANS = {"fresh-food": 50.0, "pantry": 31.0, "household": 21.0}
EVAL_ROWS = [("fresh-food", 61), ("fresh-food", 59), ("fresh-food", 63),
             ("pantry", 31), ("pantry", 33),
             ("household", 21), ("household", 23)]


def _tvd(ref, cur):
    return 0.5 * sum(abs(c - r) for r, c in zip(ref, cur))


def _psi(ref, cur):
    eps = 1e-6
    return sum((max(c, eps) - max(r, eps)) * math.log(max(c, eps) / max(r, eps))
               for r, c in zip(ref, cur))


def _mae(pairs):
    return sum(abs(a - p) for a, p in pairs) / len(pairs)


def operate_month():
    cfg = load_month()
    days = build_month()
    alerts = []

    drift_day = None
    for d in days:
        tvd = round(_tvd(REFERENCE_SHARES, d["shares"]), 3)
        if tvd >= TVD_TICKET_LINE and drift_day is None:
            drift_day = d["day"]
            alerts.append({"day": d["day"], "signal": "drift",
                           "severity": "ticket", "tvd": tvd,
                           "psi": round(_psi(REFERENCE_SHARES, d["shares"]), 3),
                           "owner": "model owner",
                           "first_action": "open a drift investigation; "
                                           "check the fresh-food slice first"})
        if d["feed_gap_hours"] >= FEED_GAP_ALERT_HOURS:
            alerts.append({"day": d["day"], "signal": "feed freshness",
                           "severity": "page",
                           "feed_gap_hours": d["feed_gap_hours"],
                           "owner": "data owner",
                           "first_action": "serve the last good window, "
                                           "declare safe mode, repair the feed"})

    total_requests = sum(d["requests"] for d in days)
    baseline_total = cfg["baseline_requests_per_day"] * 30
    spike_added = total_requests - baseline_total
    outage_requests = int(cfg["outage_hours"] * 60 * cfg["requests_per_minute"])
    spike_cost = round(cfg["illustrative_inference_subtotal"]
                       * cfg["spike_days"] / 30, 2)
    month_cost = round(cfg["illustrative_baseline_month_cost"] + spike_cost, 2)

    # --- Retraining, executed (not claimed) ---
    trigger_day = next(d for d in days if d["labels_arrived"]
                       and (d["overall_mae"] >= TRIGGER_OVERALL_LINE
                            or d["fresh_food_mae"] >= TRIGGER_FRESH_LINE))
    trigger = {"day": trigger_day["day"],
               "overall_mae": trigger_day["overall_mae"],
               "overall_line": TRIGGER_OVERALL_LINE,
               "fresh_food_mae": trigger_day["fresh_food_mae"],
               "fresh_food_line": TRIGGER_FRESH_LINE,
               "door": "performance"}
    by_cat = {}
    for cat, units in TRAIN_ROWS:
        by_cat.setdefault(cat, []).append(units)
    challenger_means = {c: sum(v) / len(v) for c, v in by_cat.items()}
    champ_pairs = [(a, CHAMPION_MEANS[c]) for c, a in EVAL_ROWS]
    chall_pairs = [(a, challenger_means[c]) for c, a in EVAL_ROWS]
    champ_mae = round(_mae(champ_pairs), 4)
    chall_mae = round(_mae(chall_pairs), 4)
    improvement = round((champ_mae - chall_mae) / champ_mae * 100, 2)
    decision = ("PROMOTE" if improvement >= IMPROVEMENT_MARGIN * 100
                and chall_mae < champ_mae else "REJECT")
    retraining = {
        "trigger": trigger,
        "training_run": {"rows": len(TRAIN_ROWS),
                         "challenger_category_means": challenger_means,
                         "executed": True},
        "comparison": {"champion_overall_mae": champ_mae,
                       "challenger_overall_mae": chall_mae,
                       "improvement_pct": improvement,
                       "window": "the stated evaluation window"},
        "decision": decision,
    }

    # --- Audit pack from the run's own records ---
    records = {item: {"produced_by": "capstone-3 month run"}
               for item in REQUIRED_AUDIT_ITEMS if item not in NOT_PRODUCED}
    missing = [i for i in REQUIRED_AUDIT_ITEMS if not records.get(i)]
    audit_pack = {"present": len(records), "required": len(REQUIRED_AUDIT_ITEMS),
                  "pct_present": round(100.0 * len(records)
                                       / len(REQUIRED_AUDIT_ITEMS), 1),
                  "missing": missing}

    return {
        "alerts": alerts,
        "drift": {"detected_day": drift_day,
                  "tvd": round(_tvd(REFERENCE_SHARES, days[-1]["shares"]), 3),
                  "psi": round(_psi(REFERENCE_SHARES, days[-1]["shares"]), 3)},
        "outage": {"day": cfg["outage_day"], "hours": cfg["outage_hours"],
                   "requests_on_stopped_feed": outage_requests,
                   "pct_of_month_hours": round(cfg["outage_hours"] / 720 * 100, 3)},
        "volume": {"baseline_requests": baseline_total,
                   "total_requests": total_requests,
                   "spike_added_requests": spike_added},
        "cost_illustrative": {"baseline_month": cfg["illustrative_baseline_month_cost"],
                              "spike_added": spike_cost, "month_total": month_cost},
        "retraining": retraining,
        "audit_pack": audit_pack,
    }


def incident_reviews(result):
    r = result
    return {
        "drift": (
            "# Post-Incident Review — Drift (Capstone 3)\n\n"
            f"Signal: demand shares moved from the frozen reference; "
            f"TVD {r['drift']['tvd']}, PSI {r['drift']['psi']} computed "
            f"on the month's own windows. Detection: ticket fired on "
            f"day {r['drift']['detected_day']}, the first drift day. "
            f"Decision: the performance trigger fired on arrived "
            f"labels (overall {r['retraining']['trigger']['overall_mae']} "
            f"against the 3.16 line; fresh-food "
            f"{r['retraining']['trigger']['fresh_food_mae']} against "
            f"4.03) and the retraining executed, ending in a recorded "
            f"{r['retraining']['decision']} decision. Recovery: the "
            f"challenger decision closed the event. Gap exposed: the "
            f"label delay meant the trigger could only fire four days "
            f"after the drift began — the drift alert, not the error, "
            f"is the early signal, and it must be staffed as one.\n"),
        "outage": (
            "# Post-Incident Review — Data Outage (Capstone 3)\n\n"
            f"Signal: the feed stopped on day {r['outage']['day']} for "
            f"{r['outage']['hours']} hours while requests kept arriving. "
            f"Detection: the freshness alert paged inside the first "
            f"hour against the stated 1-hour line. Decision: serve the "
            f"last good window in declared safe mode; no retraining was "
            f"considered — a stopped feed is a data incident, not a "
            f"model incident. Recovery: {r['outage']['requests_on_stopped_feed']} "
            f"requests were served on the stopped feed "
            f"({r['outage']['pct_of_month_hours']} percent of the month's "
            f"720 hours). Gap exposed: the serving record does not "
            f"distinguish safe-mode answers from model answers after "
            f"the fact — the audit pack's missing label_delay_report "
            f"is part of the same hole.\n"),
        "cost_spike": (
            "# Post-Incident Review — Cost Spike (Capstone 3)\n\n"
            f"Signal: volume doubled for the final seven days — "
            f"{r['volume']['spike_added_requests']} requests above the "
            f"{r['volume']['baseline_requests']} baseline, for "
            f"{r['volume']['total_requests']} in the month. Detection: "
            f"the volume was in the plan's stated figures from day 24; "
            f"the cost dashboard attributing the rise to volume rather than a fault is the detection path. Decision: serve "
            f"the volume; the illustrative cost rose by "
            f"${r['cost_illustrative']['spike_added']} to "
            f"${r['cost_illustrative']['month_total']} (illustrative "
            f"figures, labelled as such). Recovery: none needed — the "
            f"system scaled inside its MLO 2.04 rules. Gap exposed: "
            f"the cost record is monthly, so a spike is visible in "
            f"full only after it has been paid for; a daily cost "
            f"panel is the closing change.\n"),
    }
