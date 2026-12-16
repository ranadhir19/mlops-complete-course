# MLO 3.03 — Governance: Lineage, Audit and Approval Gates

Runnable build for MLO 3.03 Part C, consuming the registry, the
pipeline evidence, the deployment records, the MLO 3.01
monitoring record and the MLO 3.02 promotion records:

- `governance/gates.json` — the promotion gate and the
  deployment gate as design settings: required evidence lists,
  a 14-day evidence age line, an approver pool, a quorum of two,
  and the separation-of-duties rule.
- `governance/gate.py` — the gate engine: checks every evidence
  item against the records themselves, collects named approvals,
  and writes the decision with any failing item named. On Azure
  the same gates run with the platform's approval tooling and
  produce the same record fields.
- `governance/lineage.py` — walks a sampled prediction backwards
  through the seven links of the Whiteboard chain; the provided
  sample traces 37 of 40 (92.5 percent), with 3 breaks located at
  the data snapshot link.
- `governance/audit_pack.py` — generates the audit pack from the
  system's own records only, scored against the 20 required
  items (6 promotion, 5 deployment, 5 monitoring, 4 change).
  The provided records hold 17 of 20 (85.0 percent); the three
  missing items are named in the pack, never omitted silently.
- `governance/model_card.py` — renders the serving model's card
  from its records, so the card claims no figure the records do
  not hold.

Run: `python3 validate.py`.

## Mapping to the planning document's section 2 principles

- **Reproducibility is the foundation.** Lineage is captured by
  construction; a prediction that cannot be walked back to data
  and code is reported at its missing link.
- **Everything that can break is tested or monitored.** Every
  refusal the gate can issue is fired deliberately in the tests.
- **Deployments are experiments.** No deployment passes without
  an armed rollback record — reversibility is evidence, not
  intention.
- **The lifecycle is one system.** The pack is assembled from
  the whole loop's records, and its gaps are the loop's gaps.
