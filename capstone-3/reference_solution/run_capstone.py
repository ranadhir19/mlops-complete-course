"""Run the Capstone 3 reference operation of the scripted month
and write its record and the three post-incident reviews."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from month_run import operate_month, incident_reviews  # noqa: E402


def main():
    result = operate_month()
    out = HERE / "month_record.json"
    out.write_text(json.dumps(result, indent=2))
    reviews_dir = HERE / "reviews"
    reviews_dir.mkdir(exist_ok=True)
    for name, text in incident_reviews(result).items():
        (reviews_dir / f"review_{name}.md").write_text(text)
    rt = result["retraining"]
    print(f"alerts: {len(result['alerts'])} "
          f"({', '.join(a['signal'] for a in result['alerts'])})")
    print(f"drift detected day {result['drift']['detected_day']}: "
          f"TVD {result['drift']['tvd']}, PSI {result['drift']['psi']}")
    print(f"outage day {result['outage']['day']}: "
          f"{result['outage']['requests_on_stopped_feed']} requests on a "
          f"stopped feed ({result['outage']['pct_of_month_hours']} percent "
          f"of the month's hours)")
    print(f"volume: {result['volume']['total_requests']} requests; "
          f"illustrative cost ${result['cost_illustrative']['month_total']} "
          f"(baseline ${result['cost_illustrative']['baseline_month']} + "
          f"spike ${result['cost_illustrative']['spike_added']})")
    print(f"retraining EXECUTED: trigger day {rt['trigger']['day']}, "
          f"champion MAE {rt['comparison']['champion_overall_mae']} -> "
          f"challenger {rt['comparison']['challenger_overall_mae']} "
          f"({rt['comparison']['improvement_pct']} percent), "
          f"decision {rt['decision']}")
    print(f"audit pack: {result['audit_pack']['present']} of "
          f"{result['audit_pack']['required']} present; missing named: "
          f"{', '.join(result['audit_pack']['missing'])}")
    print(f"record written: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
