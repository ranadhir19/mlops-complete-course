# Module 2 — Packaging, Serving, Deployment, Scale

Runnable companion code for Module 2 of MLOps — The Complete
Course. Each topic folder is self-contained and carries its own
validation harness; this folder's `validate.py` runs all four.

- `mlo-2.01/` — retailer-demand 1.0.0 packaged as a versioned
  bundle (artefact hash recomputed and verified against the
  registry record at build time) and served two ways through one
  predict path: a local HTTP API and a batch scorer, with contract
  tests.
- `mlo-2.02/` — the bundle compressed two ways (int8 quantisation,
  magnitude pruning) and measured on the course's own evaluation
  set; the generated worth-it report adopts quantisation and
  rejects pruning, from the measured numbers.
- `mlo-2.03/` — a canary of candidate 1.1.0 against champion 1.0.0
  in its local equivalent: the automated rollback trigger fires on
  a real breached error ceiling and returns all traffic to the
  champion; the Azure form is documented step by step with every
  step naming its local equivalent.
- `mlo-2.04/` — a real load test of the local service, the scaling
  knee identified from the run's own output, autoscaling rules set
  from the knee, and budget alerts exercised against the
  Whiteboard's illustrative month.

Every topic carries the Part D exercise with its published rubric,
pass mark 70/100 and per-section redo routing. All systems are
fictional composites created for teaching.

Run everything:

```bash
python3 validate.py
```
