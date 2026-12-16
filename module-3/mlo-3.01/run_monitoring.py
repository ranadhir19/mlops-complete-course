"""Run MLO 3.01 monitoring end to end and write its record."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from monitoring.drift import drift_report        # noqa: E402
from monitoring.quality import run_quality        # noqa: E402
from monitoring.dashboard import build_dashboard  # noqa: E402


def main():
    rep = drift_report()
    quality = run_quality(ROOT / "data/faulty_batch.csv")
    window = {"labels_arrived": True, "label_delay_hours": 48,
              "overall_mae": 2.75, "fresh_food_mae": 3.5,
              "tvd": rep["tvd"], "psi": rep["psi"],
              "quality_status": "quarantined batch held"}
    record = {"drift": rep, "quality_faulty_batch": quality,
              "dashboard": build_dashboard(window)}
    out = ROOT / "monitoring_record.json"
    out.write_text(json.dumps(record, indent=2))
    print(f"drift: TVD {rep['tvd']}, PSI {rep['psi']}, "
          f"mean {rep['reference_mean']} -> {rep['current_mean']}")
    print(f"quality: faulty batch {quality['decision']} "
          f"({len(quality['faults'])} faults named)")
    print(f"alerts fired: {len(record['dashboard']['alert_panel'])}")
    print(f"record written: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
