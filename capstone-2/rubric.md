# Capstone 2 — Rubric

Planning document section 6 framework, 25 marks each. **Pass mark
70/100, and no section below half (below 13 of 25).**

## Sections

1. **System design quality (25)** — the bundle, serving and
   deployment design is coherent, versioned and argued from the
   brief's constraints; the Azure form is specified step by step
   with every step naming its local equivalent.
2. **Implementation correctness (25)** — the bundle verifies
   against the registry hash; the one predict path serves both
   shapes; contract tests pass, including the malformed-input
   refusal; the compression decision follows from a report that
   carries size, overall error and the fresh-food slice error for
   every variant.
3. **Operational evidence (25)** — the canary, rollback, load test
   and alerts are shown in recorded runs a reviewer can replay:
   the rollback firing on a deliberate breach with its incident
   record, the load test's stated levels and measured results.
   **Hard rule: a rollback claimed but not shown firing scores
   zero in this section regardless of other marks.**
4. **Governance and documentation (25)** — lineage, decision and
   cost-plan records are complete enough that a reviewer can
   replay the release from them alone: which artefact, which
   evidence, which decision, whose thresholds.

## Redo routing

- System design below half: redo the bundle and deployment design
  as a written design note and resubmit that section.
- Implementation correctness below half: fix the failing contract,
  bundle or compression code and resubmit with its test run.
- Operational evidence below half: re-run the canary and rollback
  demonstration as one continuous recorded run and resubmit the
  incident record.
- Governance and documentation below half: complete the lineage,
  decision and cost-plan records until a reviewer can replay the
  release from them alone, and resubmit.

If the total is below 70 after one redo round, repeat the capstone
in full.
