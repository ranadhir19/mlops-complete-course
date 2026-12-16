"""Tests for MLO 3.04: injector mix, runner timestamps and
counts, safe-mode declaration, record closure, budget scoring."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from incident.injector import load_config, shifted_counts, shares_of  # noqa: E402
from incident.game_day import run_game_day, IncidentRecord            # noqa: E402
from incident.safe_mode import serve                                  # noqa: E402


def main():
    failures = []

    def check(name, cond, detail=""):
        print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")
        if not cond:
            failures.append(name)

    cfg = load_config()
    counts = shifted_counts(1000)
    check("injector reproduces the configured mix",
          shares_of(counts) == cfg["incident_shares"], str(counts))

    result = run_game_day()
    beats = result["beats"]
    check("injection stamped 09:12", beats["injection"]["time"] == "09:12")
    check("alert stamped 09:47", beats["alert"]["time"] == "09:47",
          str(beats))
    check("decision stamped 10:05", beats["decision"]["time"] == "10:05")
    check("rollback stamped 10:23", beats["rollback"]["time"] == "10:23")
    check("detection lag 35 minutes", result["detection_lag_minutes"] == 35)
    check("exposure 71 minutes and 1,420 requests",
          result["exposure_minutes"] == 71
          and result["exposed_requests"] == 1420)
    check("355 fresh-food requests and 2,130 excess units",
          result["exposed_fresh_food_requests"] == 355
          and result["excess_units_estimate"] == 2130)
    check("drift at detection TVD 0.22, PSI 0.248, mean 32.0 to 44.4",
          result["drift_at_detection"]["tvd"] == 0.22
          and result["drift_at_detection"]["psi"] == 0.248
          and result["drift_at_detection"]["mean_before"] == 32.0
          and result["drift_at_detection"]["mean_after"] == 44.4,
          str(result["drift_at_detection"]))
    check("rollback to 1.0.0 with hash verified",
          result["rollback"]["to_version"] == "1.0.0"
          and result["rollback"]["hash_verified"])
    check("run inside both budgets scores PASS",
          result["budget_verdict"] == "PASS")

    resp = serve({"model_forecast": 10.0}, safe_mode=True)
    check("safe mode declares its status on the response",
          resp["status"] == "SAFE_MODE")
    resp2 = serve({"model_forecast": 10.0}, safe_mode=False)
    check("model path declares its status too", resp2["status"] == "MODEL")

    rec = IncidentRecord(cfg)
    rec.stamp("injection", 0)
    try:
        rec.close()
        closed = True
    except ValueError:
        closed = False
    check("record refuses to close with untimestamped beats", not closed)

    slow = dict(cfg)
    slow["monitoring_window_minutes"] = 50
    slow_result = run_game_day(slow)
    check("a run breaching the detection budget is scored FAIL in the record",
          slow_result["budget_verdict"] == "FAIL"
          and slow_result["detection_lag_minutes"] == 50)

    if failures:
        print(f"TESTS: FAIL ({', '.join(failures)})")
        return 1
    print("TESTS: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
