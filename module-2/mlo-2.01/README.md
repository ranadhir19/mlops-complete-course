# MLO 2.01 — Packaging and Serving

The reference model from Module 1 (retailer-demand 1.0.0, artefact
hash 7a5e8e68a1d04386, recorded overall MAE 2.75 and fresh-food slice
MAE 3.5) packaged as a versioned bundle and served two ways through
one shared predict path.

## Layout

- `data/` — the registry record for retailer-demand 1.0.0, the
  course's evaluation set, the source sales and promotions data the
  artefact is recomputed from, and the batch questions file (its
  last row is deliberately malformed).
- `packaging/build_bundle.py` — recomputes the registered artefact
  from the data, refuses to build if the recomputed hash does not
  match the registry record, and writes `bundle/` (`model.json` plus
  `manifest.json` naming model version 1.0.0, feature schema version
  demand-input-1.0, serving code version, and the artefact hash).
- `serving/predict.py` — the one predict path: contract validation
  (missing field, wrong type, unknown store or family are refused
  with the field named), then the forecast.
- `serving/api_server.py` — a local HTTP API on the Python standard
  library: `POST /predict`, `GET /version`, `GET /health`.
- `serving/batch_score.py` — the batch form of the same contract;
  malformed rows are refused into an errors file, never skipped.
- `serving/cache_demo.py` — a small cache illustration keyed by the
  request fields plus the model version; its freshness window is a
  design target, not a measurement.
- `tests/test_contract.py` — contract tests, including that the API
  and the batch scorer return the same forecast for the same row.
- `exercise.md` and `exercises/mlo-2.01/` — the Part D exercise.

## Run

```bash
python3 validate.py
```

No performance figure is claimed anywhere in this topic: a single
local run on a teaching machine measures the machine, not the
design. gRPC is taught in the lesson as the second protocol shape
and is deliberately not built; the contract is written so the
protocol could change without the contract changing.
