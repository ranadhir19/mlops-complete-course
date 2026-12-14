# MLO 1.02 — Data Pipelines and Feature Stores

Runnable companion code for topic MLO 1.02 of *MLOps — The Complete
Course*. Everything here is original teaching code for a fictional
retailer, runs locally with the Python 3 standard library only, and
needs no cloud account, no package install and no network.

## Layout

- `reference_system/data/schemas/sales_schema.json` — the ingestion
  contract as data: version `1.0.0`, columns, types, allowed values,
  ranges, freshness, volume, the uniqueness key, and the batch
  quarantine threshold. A contract change is a reviewed diff to this
  file, never a quiet edit inside a script.
- `reference_system/data/pipeline.py` — validated ingestion. Checks
  run in contract order (schema, ranges and allowed values,
  freshness, volume, uniqueness). One bad record is rejected to
  quarantine with its reason; a batch whose rejection rate crosses
  the threshold is quarantined whole; a schema change, a stale feed
  or an out-of-band batch halts the run with the clause named.
- `reference_system/data/fixtures/` — small original teaching data:
  a clean week and a planted-fault batch (a duplicate, a negative
  quantity, an unknown family).
- `reference_system/features/definitions.py` — each feature defined
  once, as a tested pure function: sales totals over the last 7 and
  28 days, days since last promotion, the planned-promotion flag as
  known at a stated time, and distance to the next holiday.
- `reference_system/features/store.py` — the minimal feature store:
  a plain local file in which every value carries the period it
  describes (`period_start`/`period_end`) and the time it became
  knowable (`available_at`).
- `reference_system/features/readers.py` — two readers sharing the
  one definition module: an offline reader that builds training
  examples by point-in-time join, and a batch scoring reader that
  builds the row for the next decision. The join's time rule — use
  only values with `available_at` on or before the decision time —
  lives here, in one place.
- `tests/` — `test_pipeline.py` (validation, quarantine, halts),
  `test_transformations.py` (windows and the ugly cases: no history,
  a same-day promotion, a moved holiday),
  `test_point_in_time.py` (the planted-future test: it fails under
  the naive join and passes with the time rule), and
  `leak_demo.py` (the naive-mode assertion on its own; it is
  supposed to exit 1 — that failure is the lesson).
- `exercises/mlo-1.02/` — the Part D audit exercise: a runnable
  pharmacy pipeline with three planted silent doors, and the
  reference audit sealed in its own folder. See `exercise.md`.
- `validate.py` — runs all tests plus smoke runs; exit 0 is pass.

## Run it

```
python3 validate.py
python3 reference_system/data/pipeline.py
python3 tests/leak_demo.py   # exits 1 on purpose: the leak, shown
```

## How this topic maps to the course's four principles

The planning document (§2) teaches every topic from four
principles. MLO 1.02 maps to them explicitly:

1. **Reproducibility.** The contract is a versioned file and every
   feature value records where it came from and when it became
   knowable, so any training example can be rebuilt — and audited —
   from the stored values and the schema version alone.
2. **Test-or-monitor.** Nothing here is trusted on arrival:
   validation tests data at the boundary, transformation tests
   cover the ugly cases, and the planted-future test proves the
   join's time rule by failing when the rule is removed.
3. **Deployments as experiments.** A pipeline that can say what it
   refused, quarantined or halted on — with reasons — gives every
   later deployment a trustworthy baseline to be compared against;
   a silent pipeline makes every comparison meaningless.
4. **One lifecycle.** The same definitions feed training and
   scoring, and the validated, time-honest outputs of this topic
   are exactly what MLO 1.03 will track and register and MLO 1.04
   will gate — one lifecycle, no side copies.

All systems named here are fictional composites created for
teaching. No real retailer or pharmacy data is used anywhere.
