"""Decay dashboard data and alert evaluation for MLO 3.01.

Three panels in the taught order: label panel (real error only
where labels have arrived), proxy panel (drift and quality,
labelled proxies), alert panel (crossings with owners/actions).
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASELINES = {"overall_mae": 2.75, "fresh_food_mae": 3.5}


def load_alerts():
    return json.loads((HERE / "alerts.json").read_text())["alerts"]


def evaluate_alerts(values, slice_name="overall"):
    fired = []
    for rule in load_alerts():
        if rule["signal"] not in values:
            continue
        value = values[rule["signal"]]
        if value >= rule["page_line"]:
            severity, line = rule["page_severity"], rule["page_line"]
        elif value >= rule["ticket_line"]:
            severity, line = rule["ticket_severity"], rule["ticket_line"]
        else:
            continue
        fired.append({
            "signal": rule["signal"], "value": value, "threshold": line,
            "severity": severity, "slice": slice_name,
            "owner": rule["owner"], "first_action": rule["first_action"],
        })
    return fired


def build_dashboard(window):
    label_panel = {
        "labels_arrived": window["labels_arrived"],
        "label_delay_hours": window["label_delay_hours"],
        "overall_mae": window["overall_mae"] if window["labels_arrived"] else None,
        "fresh_food_mae": window["fresh_food_mae"] if window["labels_arrived"] else None,
        "baselines": BASELINES,
        "note": ("no error figure is shown for a window whose labels "
                 "have not arrived" if not window["labels_arrived"]
                 else "real error from arrived labels"),
    }
    proxy_panel = {
        "kind": "proxy",
        "tvd": window["tvd"], "psi": window["psi"],
        "quality_status": window["quality_status"],
    }
    values = {"tvd": window["tvd"], "psi": window["psi"]}
    if window["labels_arrived"]:
        values["overall_mae"] = window["overall_mae"]
    return {
        "label_panel": label_panel,
        "proxy_panel": proxy_panel,
        "alert_panel": evaluate_alerts(values),
    }
