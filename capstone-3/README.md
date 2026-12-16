# Capstone 3 — Run It in Production

The Module 3 capstone (the course capstone) of MLOps — The
Complete Course: operate the Capstone 2 service through a
scripted production month with three injected events — drift, a
4.5-hour data outage, and a final-week cost spike.

- `brief.md` — the capstone brief.
- `rubric.md` — the section 6 rubric (25 x 4, pass 70/100, no
  section below half, the zero-for-unshown-retraining rule).
- `starter/` — the scripted month and the monitoring, retraining
  and audit modules, with three planted faults pinned by the
  reference tests.
- `reference_solution/` — the reference operation of the month:
  monitoring that detects the drift and the outage, a retraining
  that actually executes, an audit pack that names its missing
  items, and a post-incident review per event.

Run: `python3 validate.py`.
