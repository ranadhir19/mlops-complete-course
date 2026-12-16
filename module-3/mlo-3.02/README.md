# MLO 3.02 — Retraining Triggers and Pipelines

Runnable build for MLO 3.02 Part C, consuming the MLO 3.01
monitoring record and the registry record for retailer-demand
1.0.0 (artefact hash 7a5e8e68a1d04386):

- `retraining/policy.json` — the three doors (scheduled,
  performance, data), each with signal, threshold as a design
  setting, owner and allowed action. The performance lines are
  derived from the recorded baselines: 2.75 x 1.15 = 3.16
  overall, 3.5 x 1.15 = 4.03 fresh-food.
- `retraining/trigger.py` — evaluates the monitoring record per
  door and writes the figure, the line, open or shut, and the
  evidence used. On the Whiteboard's figures all three doors
  open: 18,400 rows against the 5,000 minimum, error 3.42 / 4.31
  against the 3.16 / 4.03 lines, TVD 0.21 against its 0.20 line.
  On Azure the same evaluation runs with the platform's
  scheduling tooling and produces the same record fields.
- `retraining/audit.py` — the label-selection audit: a
  retraining set labelled by score alone fails with the missing
  prediction ranges named, and the pipeline halts.
- `run_retraining.py` — validated ingestion's successor run: a
  self-recording retraining run that trains a challenger,
  evaluates it against the champion on one window, and records
  the promote-or-reject decision with complete lineage.
- `retraining/promote.json` + `promote.py` — the promotion rule:
  fixed thresholds, slice maximum (fresh-food 4.03) and the
  stated 5 percent improvement margin. The Whiteboard's
  challenger (3.42 to 2.98 = 12.87 percent; fresh-food 4.31 to
  3.71 = 13.92 percent) promotes; a headline win with a failed
  slice, and a win below the margin, are both rejected.

Run: `python3 validate.py`.

## Mapping to the planning document's section 2 principles

- **Reproducibility is the foundation.** The challenger is
  registered with complete lineage or not at all.
- **Everything that can break is tested or monitored.** The
  trigger, the audit and the promotion rule each carry tests
  that fire them deliberately, including the refusal cases.
- **Deployments are experiments.** Promotion deploys by the
  MLO 2.03 canary pattern with its rollback trigger armed.
- **The lifecycle is one system.** The trigger consumes
  monitoring's record; the decision hands governance its
  evidence in MLO 3.03.
