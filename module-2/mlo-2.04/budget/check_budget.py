"""The budget alert rule for MLO 2.04, exercised for real.

A month record crossing a stated alert line produces an alert
naming the line, the threshold and the owner; a record below the
line produces none. The demonstration record is the Whiteboard's
illustrative month (309.90 dollars against the 350 dollar
design-target budget): it crosses the 80 percent line at 280
dollars, so the alert fires and its delivery record is written to
budget/alert_record.json.
"""
import json
import sys
from pathlib import Path

TOPIC = Path(__file__).resolve().parent.parent


def check(budget, month_total_usd):
    alerts = []
    for alert in budget["alerts"]:
        if month_total_usd >= alert["threshold_usd"]:
            alerts.append({
                "event": "budget_alert",
                "line": f"{int(alert['share'] * 100)} percent of the "
                        f"monthly budget",
                "threshold_usd": alert["threshold_usd"],
                "observed_usd": round(month_total_usd, 2),
                "budget_usd": budget["monthly_budget_usd_design_target"],
                "owner": alert["owner"]})
    return alerts


def main():
    budget = json.loads((TOPIC / "budget" / "budget.json").read_text())
    total = round(sum(budget["illustrative_month_lines_usd"].values()), 2)
    print(f"illustrative month total: {total} dollars (labelled "
          f"illustrative; budget design target "
          f"{budget['monthly_budget_usd_design_target']})")
    alerts = check(budget, total)
    for alert in alerts:
        print(f"ALERT: {alert['line']} crossed — observed "
              f"{alert['observed_usd']} at or above threshold "
              f"{alert['threshold_usd']}; owner: {alert['owner']}")
    assert len(alerts) == 1 and alerts[0]["threshold_usd"] == 280.0
    assert check(budget, 200.0) == [], "below-the-line record alerted"
    print("below-the-line test record (200 dollars): no alert, as required")
    (TOPIC / "budget" / "alert_record.json").write_text(
        json.dumps({"month_total_usd": total, "alerts": alerts},
                   indent=2) + "\n")
    print("alert record written: budget/alert_record.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
