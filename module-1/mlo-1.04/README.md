# MLO 1.04 — CI/CD for ML: Testing Code, Data and Models

Runnable companion code for topic MLO 1.04 of *MLOps — The Complete
Course*. Everything here is original course material, runs locally
with the **Python 3 standard library only**, and uses the fictional
retailer demand-forecasting system that runs through Module 1. No
real data, no real retailer.

## Layout

- `pipeline/run_pipeline.py` — five-stage local pipeline runner:
  (1) record the change, (2) code tests, (3) data tests,
  (4) train and record, (5) evaluation gate. A stage failure halts
  the pipeline, writes the failure and its evidence into
  `run_record.json`, and exits non-zero. Nothing is registered on
  failure.
- `pipeline/gates.json` — every threshold the pipeline enforces,
  versioned with the code: data-test bounds and tolerances, the
  headline evaluation threshold, the champion-comparison tolerance,
  and the named slices (fresh-food, promotion weeks) with their
  minimums (expressed as maximum MAE per slice). Changing this file
  is a configuration change and triggers the full pipeline.
- `pipeline/transforms.py` — the transformations under code test,
  including the pinned promotion-week definition.
- `pipeline/data_validation.py` — data tests in three kinds:
  schema, ranges, distributions (promotion share, missing-value
  fraction, basket-size spread, per-family share).
- `pipeline/train.py` — self-recording training step: it writes
  code version, data hash, parameters, metrics, artefact,
  environment and seed with every run.
- `pipeline/evaluate_gate.py` — loads candidate and champion,
  evaluates both on the same honest evaluation set, applies the
  three gate checks, and registers the candidate as
  promotion-ready **only on a full pass**, with the gate report
  attached to its registry record.
- `pipeline/registry.py` — minimal on-disk registry.
- `data/generate_snapshots.py` — deterministic fixture generator.
  It builds the honest snapshot, the degraded snapshot (the fresh
  family silently thinned — schema and ranges stay valid, so only
  the distribution assertions catch it; planted for demonstration
  and named as planted), the evaluation set, and the champion.
- `tests/test_code.py` — unit tests (including the promotion-week
  case), an integration test, and a contract test.
- `tests/test_data.py` — schema/range/distribution tests, including
  the degraded snapshot passing schema and ranges while failing
  distribution.
- `tests/test_pipeline.py` — the pipeline's own tests: the
  distribution halt before training, the slice refusal while the
  headline passes, a headline refusal, and a clean run registering
  exactly one candidate.

## Run it

```bash
python3 data/generate_snapshots.py
python3 validate.py
python3 -m pipeline.run_pipeline --snapshot data/honest_snapshot.json --out /tmp/run-honest
python3 -m pipeline.run_pipeline --snapshot data/degraded_snapshot.json --out /tmp/run-degraded
```

The honest run passes all five stages and registers one candidate.
The degraded run halts at stage 3 and registers nothing.

## How this topic maps to the course's four principles

1. **Reproducibility** — the pipeline pins code, data snapshot and
   gate configuration by hash and version before anything runs,
   training records itself, and every verdict can be re-derived
   from the run record alone.
2. **Test-or-monitor** — anything not tested here before release
   (production decay, next month's data shape) is named as
   monitoring's job in Module 3, not silently assumed; a claim
   with neither a test nor a monitor behind it is not made.
3. **Deployments as experiments** — a candidate is only ever
   compared against the champion it would replace, on the same
   evaluation set, with slice minimums — the habit that makes a
   later deployment a measured comparison rather than a hope.
4. **One lifecycle** — this pipeline is not a side tool: it is
   stages of the single lifecycle from MLO 1.01, fed by MLO 1.02's
   honest data and writing into MLO 1.03's registry and lineage,
   ending at the registered candidate Module 2 will deploy.

See `exercise.md` for the Part D tutorial exercise.
