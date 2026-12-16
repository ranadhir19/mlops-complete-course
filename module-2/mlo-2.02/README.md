# MLO 2.02 — Model Compression, Measured

The retailer-demand 1.0.0 bundle from MLO 2.01 compressed two ways
and measured on the course's own evaluation set.

## Layout

- `compression/model.py` — the reference model as a parameter
  vector (four lag weights, one uplift coefficient); its scoring
  code reproduces the recorded figures (overall MAE 2.75, fresh-food
  slice MAE 3.5) before any compressed figure is accepted.
- `compression/quantise.py` — int8 quantisation: range computed
  from the parameters themselves, scale and zero-point by the
  Part B formulae, parameters stored as levels and dequantised at
  prediction time; clipped parameters are counted.
- `compression/prune.py` — magnitude pruning at the stated
  threshold 0.3, stored sparsely (surviving values and positions
  only). No latency saving is claimed for pruning in this build.
- `compression/measure.py` — the measurement run: size (stored
  parameter payload, in the form each method actually stores it),
  overall and fresh-food slice MAE, and latency measured in the run
  on the machine, labelled as such. It writes the worth-it report.
- `compression/REPORT.md` — the generated worth-it report. In the
  recorded run the rule ADOPTED the quantised version (48% payload
  saving, no measured MAE rise on either line) and REJECTED the
  pruned version (78% saving bought with an overall MAE rise of
  124 — the four lag weights sit below the threshold, and removing
  them removes the model). The original bundle stays in service
  unless a version passes every line of the rule.
- `tests/test_compression.py` — the Part B hand example reproduced
  exactly (0.437 to level 172 to 0.44), the zero round trip, the
  half-scale bound, the pruned artefact's threshold and count, the
  manifests' parentage, and the original's recorded figures.
- `exercise.md` and `exercises/mlo-2.02/` — the Part D exercise.

Distillation is taught and compared in the lesson and deliberately
not built: the reference model is already small, so a retraining
budget would buy a saving the model's size barely offers.

## Run

```bash
python3 validate.py
```
