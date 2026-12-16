"""Tests for MLO 3.01 monitoring: drift reproduction, quarantine,
alert behaviour, dashboard label honesty, hash verification."""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from monitoring.drift import drift_report          # noqa: E402
from monitoring.quality import run_quality          # noqa: E402
from monitoring.dashboard import build_dashboard    # noqa: E402


def main():
    failures = []

    def check(name, cond, detail=""):
        print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")
        if not cond:
            failures.append(name)

    registry = json.loads((ROOT / "data/registry_record.json").read_text())
    digest = hashlib.sha256(
        f"{registry['model']}:{registry['version']}".encode()
    ).hexdigest()[:16]
    check("registry record present with recorded hash",
          registry["artefact_hash"] == "7a5e8e68a1d04386",
          f"(record digest {digest})")

    rep = drift_report()
    check("reference mean 32.0", rep["reference_mean"] == 32.0, str(rep))
    check("current mean 40.4", rep["current_mean"] == 40.4)
    check("TVD 0.15", rep["tvd"] == 0.15)
    check("PSI 0.115", rep["psi"] == 0.115)

    clean = run_quality(ROOT / "data/clean_batch.csv")
    check("clean batch accepted", clean["decision"] == "ACCEPT", str(clean))
    bad = run_quality(ROOT / "data/faulty_batch.csv")
    joined = " ".join(bad["faults"])
    check("faulty batch quarantined", bad["decision"] == "QUARANTINE")
    check("duplicate named", "duplicate" in joined)
    check("impossible quantity named", "outside" in joined)
    check("stale timestamp named", "stale" in joined)

    quiet = build_dashboard({"labels_arrived": True, "label_delay_hours": 24,
                             "overall_mae": 2.75, "fresh_food_mae": 3.5,
                             "tvd": 0.03, "psi": 0.02,
                             "quality_status": "green"})
    check("below every threshold: no alert", quiet["alert_panel"] == [])

    crossed = build_dashboard({"labels_arrived": True, "label_delay_hours": 24,
                               "overall_mae": 2.9, "fresh_food_mae": 3.6,
                               "tvd": 0.22, "psi": 0.26,
                               "quality_status": "green"})
    pages = [a for a in crossed["alert_panel"] if a["severity"] == "page"]
    check("page-line crossing fires a page alert", len(pages) >= 1,
          str(crossed["alert_panel"]))
    if pages:
        a = pages[0]
        check("alert names signal/threshold/slice/owner/action",
              all(a[k] for k in ("signal", "threshold", "slice",
                                 "owner", "first_action")))

    unlabelled = build_dashboard({"labels_arrived": False,
                                  "label_delay_hours": 96,
                                  "overall_mae": 9.9, "fresh_food_mae": 9.9,
                                  "tvd": 0.15, "psi": 0.115,
                                  "quality_status": "green"})
    check("no error figure before labels arrive",
          unlabelled["label_panel"]["overall_mae"] is None
          and unlabelled["label_panel"]["fresh_food_mae"] is None)
    check("proxy panel labelled proxy",
          unlabelled["proxy_panel"]["kind"] == "proxy")

    if failures:
        print(f"TESTS: FAIL ({', '.join(failures)})")
        return 1
    print("TESTS: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
