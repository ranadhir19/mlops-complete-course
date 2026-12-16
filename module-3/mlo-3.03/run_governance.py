"""Run MLO 3.03 governance end to end: a gate decision, the
audit pack from the system's own records, the lineage trace and
the model card; all written to governance_record.json."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from governance.gate import evaluate_gate      # noqa: E402
from governance.audit_pack import build_pack    # noqa: E402
from governance.lineage import trace_sample     # noqa: E402
from governance.model_card import render_card   # noqa: E402
from records.records import audit_records, lineage_sample, gate_records  # noqa: E402


def main():
    decision = evaluate_gate("promotion_gate",
                             {"id": "chg-1.1.0", "requester": "builder-1"},
                             gate_records(), ["approver-a", "approver-b"])
    pack = build_pack(audit_records())
    trace = trace_sample(lineage_sample())
    trace_out = {k: v for k, v in trace.items() if k != "results"}
    registry = json.loads((ROOT / "data/registry_record.json").read_text())
    card = render_card(registry, {"window": "the stated evaluation window"})
    (ROOT / "model_card.md").write_text(card)
    record = {"gate_decision": decision, "audit_pack": pack,
              "lineage_trace": trace_out}
    out = ROOT / "governance_record.json"
    out.write_text(json.dumps(record, indent=2))
    print(f"promotion gate for chg-1.1.0: {decision['decision']}")
    print(f"audit pack: {pack['present']} of {pack['required']} present "
          f"({pack['pct_present']} percent); missing named: "
          f"{', '.join(pack['missing'])}")
    print(f"lineage trace: {trace['traceable']} of {trace['sample']} "
          f"({trace['pct']} percent); breaks: {trace['breaks_by_link']}")
    print(f"record written: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
