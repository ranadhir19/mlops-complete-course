# Capstone 1 — From notebook to a registered, reproducible model

Closes **Module 1** of MLOps — The Complete Course (MLO 1.01–1.04).

- `brief.md` — the full capstone brief: provided material, the three
  planted faults, deliverables, pass mark (70/100) and redo routing.
- `rubric.md` — the published §6-framework rubric (25/25/25/25).
- `starter/` — the provided notebook model and its raw data.
- `reference_solution/` — the course's own completed capstone,
  sealed until a learner's first submission is scored; run
  `python3 validate.py` inside it to reproduce every number the
  rubric cites.
- `validate.py` (this folder) — runs the reference solution's tests
  and end-to-end run; exit 0 is the capstone's completability proof.

§2 principles mapping: **reproducibility is the foundation** (run
records, data hashes, rebuild check); **everything that can break
is tested or monitored** (boundary validation, gate-refusal tests);
**deployments are experiments** (promotion is a criteria check,
not a copy); **the lifecycle is one system** (the capstone is the
four Module 1 topics composed into one artefact).

All systems and data are fictional composites, invented for this
course. Standard-library-only Python 3; runs locally at no cost.
