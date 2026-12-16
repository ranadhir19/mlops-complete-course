# Module 3 — Run It in Production

Runnable companion code for Module 3 of MLOps — The Complete
Course. Each topic folder is self-contained and carries its own
validation harness; this folder's `validate.py` runs all four.

- `mlo-3.01/` — the reference service instrumented: a data-quality
  contract with quarantine, drift metrics (total variation
  distance and population stability index) reproducing the
  Whiteboard's hand computation, a decay dashboard and alerts.
- `mlo-3.02/` — the retraining pipeline: a three-door trigger
  policy evaluated from the monitoring record, a label-selection
  audit that halts a score-poisoned retraining set, a real
  retraining run, and a champion–challenger promotion rule.
- `mlo-3.03/` — governance as code: approval gates wired into the
  pipeline, a seven-link lineage trace, a model card rendered
  from records, and an audit pack generated from the system's own
  records that names its own missing items.
- `mlo-3.04/` — a game-day: injected drift against the reference
  service, detected by the course's own monitoring and rolled
  back through the registry, with detection lag and exposure
  computed by the runner from its own timestamps.

Every topic carries the Part D exercise with its published rubric,
pass mark 70/100 and per-section redo routing. All systems are
fictional composites created for teaching. Recorded course facts
used throughout: retailer-demand 1.0.0, artefact hash
7a5e8e68a1d04386, recorded overall MAE 2.75 and fresh-food slice
MAE 3.5; candidate 1.1.0 promoted in MLO 2.03.

Run everything:

```bash
python3 validate.py
```
