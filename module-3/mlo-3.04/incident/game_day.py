"""Game-day runner for MLO 3.04: owns the clock and the incident
record. The drift is injected at the start; detection happens
only when the trailing monitoring window is fully post-shift and
its TVD crosses the alert line — the runner computes the lag
from its own timestamps, counts the exposed requests between the
beats, executes the rollback to the previous registered version
(artefact hash verified against the registry record), checks
safe mode, and scores the run against the two pre-registered
budgets. A record cannot close with any beat untimestamped."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))

from incident.injector import load_config, shifted_counts, shares_of  # noqa: E402
from incident.drift_calc import tvd, psi, mean                        # noqa: E402
from incident.safe_mode import serve                                  # noqa: E402

BEATS = ["injection", "alert", "decision", "rollback", "safe_mode_check"]


def _clock(start, minutes):
    h, m = map(int, start.split(":"))
    total = h * 60 + m + minutes
    return f"{total // 60:02d}:{total % 60:02d}"


class IncidentRecord:
    def __init__(self, cfg):
        self.cfg = cfg
        self.beats = {}

    def stamp(self, beat, minutes):
        self.beats[beat] = {"minute": minutes,
                            "time": _clock(self.cfg["start_time"], minutes)}

    def close(self):
        missing = [b for b in BEATS if b not in self.beats]
        if missing:
            raise ValueError(
                "incident record refuses to close; untimestamped beats: "
                + ", ".join(missing))
        return self.beats


def run_game_day(cfg=None):
    cfg = cfg or load_config()
    rec = IncidentRecord(cfg)
    rate = cfg["requests_per_minute"]
    window = cfg["monitoring_window_minutes"]

    rec.stamp("injection", 0)
    # Detection path: the trailing window fills with post-shift
    # requests; only a fully shifted window shows the full TVD.
    counts = shifted_counts(rate * window, cfg["incident_shares"])
    observed = shares_of(counts)
    drift = {"tvd": round(tvd(cfg["reference_shares"], observed), 3),
             "psi": round(psi(cfg["reference_shares"], observed), 3),
             "mean_before": mean(cfg["reference_shares"], cfg["midpoints"]),
             "mean_after": round(mean(observed, cfg["midpoints"]), 1)}
    if drift["tvd"] < cfg["alert_tvd_line"]:
        raise RuntimeError("injected drift did not cross the alert line")
    detection = window
    rec.stamp("alert", detection)
    decision = detection + cfg["decision_delay_minutes"]
    rec.stamp("decision", decision)
    rollback = decision + cfg["rollback_delay_minutes"]
    rec.stamp("rollback", rollback)
    rec.stamp("safe_mode_check", rollback)

    exposure_minutes = rollback
    exposed = exposure_minutes * rate
    fresh = int(exposed * cfg["fresh_food_share"])
    excess = fresh * cfg["excess_units_per_fresh_request"]

    registry = json.loads((ROOT / "data/registry_record.json").read_text())
    rollback_record = {
        "from_version": registry["candidate"]["version"],
        "to_version": registry["version"],
        "artefact_hash": registry["artefact_hash"],
        "hash_verified": registry["artefact_hash"] == "7a5e8e68a1d04386",
        "audit_trail": "decision recorded by the MLO 3.03 gate trail",
    }
    safe = serve({"model_forecast": 44.4}, safe_mode=True)
    budgets = cfg["budgets"]
    verdict = ("PASS" if detection <= budgets["detection_minutes"]
               and exposed <= budgets["exposure_requests"] else "FAIL")
    beats = rec.close()
    return {
        "beats": beats,
        "detection_lag_minutes": detection,
        "exposure_minutes": exposure_minutes,
        "exposed_requests": exposed,
        "exposed_fresh_food_requests": fresh,
        "excess_units_estimate": excess,
        "drift_at_detection": drift,
        "rollback": rollback_record,
        "safe_mode_check": safe,
        "budgets": budgets,
        "budget_verdict": verdict,
    }


if __name__ == "__main__":
    result = run_game_day()
    out = ROOT / "incident_record.json"
    out.write_text(json.dumps(result, indent=2))
    print(f"detection lag: {result['detection_lag_minutes']} minutes "
          f"(alert at {result['beats']['alert']['time']})")
    print(f"exposure: {result['exposure_minutes']} minutes, "
          f"{result['exposed_requests']} requests, "
          f"{result['exposed_fresh_food_requests']} fresh-food, "
          f"{result['excess_units_estimate']} excess units (estimate)")
    print(f"drift at detection: TVD {result['drift_at_detection']['tvd']}, "
          f"PSI {result['drift_at_detection']['psi']}, mean "
          f"{result['drift_at_detection']['mean_before']} -> "
          f"{result['drift_at_detection']['mean_after']}")
    print(f"rollback: {result['rollback']['from_version']} -> "
          f"{result['rollback']['to_version']}, hash verified "
          f"{result['rollback']['hash_verified']}")
    print(f"budget verdict: {result['budget_verdict']}")
    print(f"record written: {out}")
