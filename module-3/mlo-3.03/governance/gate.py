"""Gate engine for MLO 3.03: checks a change request's evidence
against the records themselves, collects named approvals, and
writes the decision — pass or refusal, with the failing item or
the declining approver named."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load_gates():
    return json.loads((HERE / "gates.json").read_text())


def evaluate_gate(gate_name, change, records, approvals, gates=None):
    gates = gates or load_gates()
    gate = gates[gate_name]
    refusals = []
    for item in gate["required_evidence"]:
        rec = records.get(item)
        if rec is None:
            refusals.append(f"missing evidence item: {item}")
        elif rec.get("age_days", 0) > gate["evidence_age_days"]:
            refusals.append(
                f"evidence expired: {item} is {rec['age_days']} days old, "
                f"past the {gate['evidence_age_days']}-day line")
    eligible = []
    for approver in approvals:
        if approver == change["requester"]:
            refusals.append(
                f"self-approval refused: {approver} is the requester "
                f"(separation of duties)")
        elif approver not in gate["approver_pool"]:
            refusals.append(f"approver not in the pool: {approver}")
        elif approver not in eligible:
            eligible.append(approver)
    if len(eligible) < gate["quorum"]:
        refusals.append(
            f"quorum not met: {len(eligible)} eligible approvals, "
            f"{gate['quorum']} required")
    return {"gate": gate_name, "change": change["id"],
            "decision": "REFUSED" if refusals else "PASS",
            "refusals": refusals, "eligible_approvals": eligible}
