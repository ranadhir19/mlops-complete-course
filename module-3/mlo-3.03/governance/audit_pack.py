"""Audit pack generator for MLO 3.03: assembles the pack from
the system's own records only, scores it against the twenty-item
required list, and names every missing item in the pack itself."""
REQUIRED = {
    "promotion": ["promotion_request", "evaluation_record",
                  "slice_report", "approval_record",
                  "promotion_decision", "lineage_record"],
    "deployment": ["deployment_record", "traffic_share_record",
                   "rollback_record", "canary_report",
                   "deployment_decision"],
    "monitoring": ["quality_log", "drift_report", "alert_log",
                   "label_delay_report", "decay_dashboard_record"],
    "change": ["change_request", "change_approval",
               "post_change_review", "incident_link_record"],
}


def build_pack(records):
    """records: dict mapping item name to a record (or absent)."""
    groups, missing, present = {}, [], 0
    for group, items in REQUIRED.items():
        groups[group] = {}
        for item in items:
            if records.get(item):
                groups[group][item] = "present"
                present += 1
            else:
                groups[group][item] = "MISSING"
                missing.append(item)
    total = sum(len(v) for v in REQUIRED.values())
    return {"groups": groups, "present": present, "required": total,
            "pct_present": round(100.0 * present / total, 1),
            "missing": missing}
