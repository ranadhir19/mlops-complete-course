"""The reference system's own records, as data, for MLO 3.03.

The audit records set deliberately holds 17 of the 20 required
items (the Whiteboard's worked example): the missing three are a
deployment item (canary_report), a monitoring item
(label_delay_report) and a change item (post_change_review).
The lineage sample holds 40 predictions, 37 fully traceable and
3 broken at the data_snapshot link (92.5 percent).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from governance.lineage import CHAIN  # noqa: E402

MISSING_ITEMS = ["canary_report", "label_delay_report", "post_change_review"]

ALL_ITEMS = ["promotion_request", "evaluation_record", "slice_report",
             "approval_record", "promotion_decision", "lineage_record",
             "deployment_record", "traffic_share_record", "rollback_record",
             "canary_report", "deployment_decision",
             "quality_log", "drift_report", "alert_log",
             "label_delay_report", "decay_dashboard_record",
             "change_request", "change_approval", "post_change_review",
             "incident_link_record"]


def audit_records():
    return {item: {"source": "system records", "age_days": 3}
            for item in ALL_ITEMS if item not in MISSING_ITEMS}


def lineage_sample():
    sample = []
    for i in range(40):
        pred = {link: f"{link}-{i}" for link in CHAIN}
        if i >= 37:
            pred["data_snapshot"] = None
        sample.append(pred)
    return sample


def gate_records(age_days=3):
    return {
        "evaluation_record": {"age_days": age_days},
        "data_snapshot_link": {"age_days": age_days},
        "training_run_record": {"age_days": age_days},
        "slice_report": {"age_days": age_days},
        "promotion_decision": {"age_days": age_days},
        "rollback_record_armed": {"age_days": age_days},
    }
