# MLO 3.01 — Monitoring: Drift, Decay and Data Quality

Runnable build for MLO 3.01 Part C. The reference service
(retailer-demand 1.0.0, artefact hash 7a5e8e68a1d04386, recorded
overall MAE 2.75 / fresh-food slice MAE 3.5) is instrumented with:

- `monitoring/quality.json` + `quality.py` — the data-quality
  contract (completeness, duplicates, ranges, freshness, unseen
  categories); a failing batch is quarantined with each fault
  named. On Azure the same contract runs in the pipeline with the
  platform's data tooling and produces the same record fields;
  the local run is the equivalent a learner can reproduce free.
- `monitoring/drift.json` + `drift.py` — the frozen reference
  window and the Whiteboard's method (TVD, PSI, window means).
  Run on the Whiteboard's shares it reproduces mean 32.0 to 40.4,
  TVD 0.15 and PSI 0.115, computed by the code.
- `monitoring/dashboard.py` — the three-panel decay dashboard
  (label, proxy, alert). The label panel shows no error figure
  for a window whose labels have not arrived.
- `monitoring/alerts.json` — thresholds as design settings, each
  with severity, owner and first action.

Run: `python3 validate.py` (tests plus the end-to-end run, which
writes `monitoring_record.json`).

## Mapping to the planning document's section 2 principles

- **Reproducibility is the foundation.** Reference windows, drift
  configuration and alert files are versioned configuration
  beside the code; every figure is filed with its window.
- **Everything that can break is tested or monitored.** Quality
  is checked, drift is monitored, decay is measured against
  labels, and every alert is fired deliberately in the tests.
- **Deployments are experiments.** A proxy crossing earns an
  investigation with an escalation condition, not a reflex.
- **The lifecycle is one system.** Monitoring consumes the
  registry record and hands confirmed-decay evidence forward to
  retraining in MLO 3.02.
