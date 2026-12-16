"""Tests for MLO 3.03: gate pass and each named refusal, the
audit pack's honest tally, the lineage trace, the model card."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from governance.gate import evaluate_gate        # noqa: E402
from governance.audit_pack import build_pack      # noqa: E402
from governance.lineage import trace_sample       # noqa: E402
from governance.model_card import render_card     # noqa: E402
from records.records import audit_records, lineage_sample, gate_records  # noqa: E402

CHANGE = {"id": "chg-1.1.0", "requester": "builder-1"}
APPROVALS = ["approver-a", "approver-b"]


def main():
    failures = []

    def check(name, cond, detail=""):
        print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")
        if not cond:
            failures.append(name)

    v = evaluate_gate("promotion_gate", CHANGE, gate_records(), APPROVALS)
    check("complete evidence + two eligible approvals passes",
          v["decision"] == "PASS", str(v))

    recs = gate_records()
    del recs["data_snapshot_link"]
    v = evaluate_gate("promotion_gate", CHANGE, recs, APPROVALS)
    check("missing data snapshot link refused, link named",
          v["decision"] == "REFUSED"
          and any("data_snapshot_link" in r for r in v["refusals"]), str(v))

    v = evaluate_gate("promotion_gate", CHANGE, gate_records(age_days=21),
                      APPROVALS)
    check("expired evaluation evidence refused as expired",
          v["decision"] == "REFUSED"
          and any("expired" in r for r in v["refusals"]), str(v))

    v = evaluate_gate("promotion_gate", CHANGE, gate_records(),
                      ["builder-1", "approver-a"])
    check("self-approval refused with the rule named",
          v["decision"] == "REFUSED"
          and any("separation of duties" in r for r in v["refusals"]), str(v))

    recs = gate_records()
    del recs["rollback_record_armed"]
    v = evaluate_gate("deployment_gate", CHANGE, recs, APPROVALS)
    check("deployment without an armed rollback record refused",
          v["decision"] == "REFUSED"
          and any("rollback_record_armed" in r for r in v["refusals"]), str(v))

    pack = build_pack(audit_records())
    check("audit pack scores 17 of 20 = 85.0 percent",
          pack["present"] == 17 and pack["required"] == 20
          and pack["pct_present"] == 85.0, str(pack["missing"]))
    check("audit pack names every missing item",
          sorted(pack["missing"]) == ["canary_report",
                                      "label_delay_report",
                                      "post_change_review"])

    sample = trace_sample(lineage_sample())
    check("lineage trace 37 of 40 = 92.5 percent",
          sample["traceable"] == 37 and sample["pct"] == 92.5, str(sample))
    check("breaks located at the data_snapshot link",
          sample["breaks_by_link"] == {"data_snapshot": 3})

    registry = json.loads((ROOT / "data/registry_record.json").read_text())
    card = render_card(registry, {"window": "the stated evaluation window"})
    check("model card carries only recorded figures",
          "7a5e8e68a1d04386" in card and "2.75" in card and "3.5" in card)
    card2 = render_card(registry, {})
    check("model card declines to claim an unrecorded window",
          "not claimed" in card2)

    if failures:
        print(f"TESTS: FAIL ({', '.join(failures)})")
        return 1
    print("TESTS: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
