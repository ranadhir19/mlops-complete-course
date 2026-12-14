# MLO 1.03 — Experiment Tracking and the Model Registry

Runnable companion code for MLO 1.03 of MLOps — The Complete Course.
Everything here runs locally with the **Python 3 standard library
only** — no tracking platform, no registry service, no installs.

The lesson in one line: a model you cannot reproduce is a rumour.
This folder builds the lifecycle a memory: training runs that record
themselves, a registry that is the one answer to "what is serving
and where did it come from", and a promotion step controlled by
criteria, not confidence.

## Files

- `tracking.py` — the self-recording tracking module. At run start it
  captures the code version, the data snapshot identifier and content
  hash (read from the snapshot it actually opens), the full resolved
  parameter set (defaults included), the seed and the environment.
  At run end it writes one run record per run. A run that crashes
  still leaves a record, marked failed, with the error recorded.
  It also provides `rebuild_from_record`, which rebuilds an artefact
  from a run record alone and writes the rebuild evidence.
- `registry.py` — the minimal on-disk registry: one record per model
  version, an append-only stage history, stage transitions only
  through `Registry.transition` (which refuses a transition whose
  required evidence is absent and names what is missing), the
  three-criterion `promotion_check`, and `lineage_query`, which walks
  a registered version back to its data snapshot and code commit and
  reports a named break if any link does not resolve.
- `demo.py` — the Coding Session beats, runnable end to end: three
  sibling runs, one crashed run, a registration, a promotion refused
  for missing rebuild evidence, a rebuild from the record alone, the
  promotion passing, and a lineage query.
- `tests/run_tests.py` — the test suite (plain `python3`, exit 0 on
  pass).
- `exercise.md` and `exercise_data/mealkit/` — the Part D tutorial
  exercise (see below). The reference trace is sealed in
  `exercise_reference/` — attempt first, compare after.
- `validate.py` — compiles every file, runs the tests, and checks
  the exercise data (worked chain complete; offending chain carries
  exactly the one planted break). Exit 0 means green.

## Run it

```
python3 demo.py
python3 tests/run_tests.py
python3 validate.py
```

## The three promotion criteria

A staging-to-production promotion passes only when all three hold,
each checkable from records alone:

1. **Threshold** — the recorded evaluation metric meets the agreed
   threshold on the named evaluation snapshot.
2. **Reproducibility** — a rebuild record exists whose artefact hash
   matches the original, or whose metric matches within the recorded
   tolerance.
3. **Lineage** — every link from the version back through its run to
   a data snapshot and a code commit resolves.

Fail any one and the transition is refused, with the failing
criterion named.

## How this topic maps to the course's four principles

- **Reproducibility** — the run record is written by the training
  code itself, and promotion requires proof, not a promise: a model
  is rebuilt from its record alone and the rebuild must match before
  the model may serve. The reproducibility property is tested, not
  asserted (`tests/run_tests.py`).
- **Test-or-monitor** — the registry's records are the testable
  surface of the lifecycle: the promotion check tests threshold,
  rebuild evidence and lineage on every promotion, and the same
  records are what later monitoring and incident work (Module 3)
  will interrogate. A failed or crashed run is recorded and tested
  for, never silently dropped.
- **Deployments as experiments** — a registered version enters
  production only through staged transitions (candidate, staging,
  production), each appended to an evidence-carrying stage history,
  so every deployment is a recorded, comparable event with the
  criteria it passed — the same discipline an experiment applies to
  its runs.
- **One lifecycle** — nothing here is a side system. The snapshot
  and feature versions arrive from MLO 1.02's data stage, the run
  record is produced inside the training step of the MLO 1.01
  lifecycle, and this registry becomes the only door MLO 1.04's CI
  pipeline may push a model through. Tracking, registry and
  promotion are stages of the one lifecycle, not tools beside it.

## Honesty notes

The retailer of the reference system and the meal-kit company of the
exercise are fictional composites created for teaching; no real
production data is used. All output shown in the lesson is the
actual output of these programs, run locally.
