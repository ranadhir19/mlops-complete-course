# Capstone 3 — Rubric

Planning document section 6 framework, 25 marks each. **Pass
mark 70/100, and no section below half (below 13 of 25).**
Grading emphasis: detection, decision quality and the audit
pack's verifiability.

## Sections

1. **System design quality (25)** — the monitoring, alerting and
   retraining policy design is coherent and argued from the
   brief's constraints, with thresholds stated in advance.
2. **Implementation correctness (25)** — the drift and freshness
   checks compute what they claim on the month's own data; the
   retraining pipeline's trigger, audit and promotion rule behave
   as specified, including their refusals.
3. **Operational evidence (25)** — the month is shown in recorded
   runs a reviewer can replay: the alert log, the retraining
   record, the three incident records. **Hard rule: a retraining
   claimed but not shown executing — trigger, training run,
   comparison and decision — scores zero in this section
   regardless of other marks.**
4. **Governance and documentation (25)** — the audit pack is
   generated from the system's own records with its
   present-and-missing count stated and every missing item
   named, and the post-incident reviews let a reviewer replay
   the month from the records alone.

## Redo routing

- System design below half: redo the monitoring, alerting and
  retraining policy design as a written design note and resubmit
  that section.
- Implementation correctness below half: fix the failing check,
  metric or pipeline code and resubmit with its test run.
- Operational evidence below half: re-run the scripted month (or
  the failed event's window of it) as one continuous recorded run
  and resubmit the alert log, the retraining record and the
  incident records it produces.
- Governance and documentation below half: complete the audit
  pack and the post-incident reviews until a reviewer can replay
  the month from them alone, and resubmit.

If the total is below 70 after one redo round, repeat the
capstone in full.
