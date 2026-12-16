# MLO 2.04 — Scaling and Cost

The reference service load-tested for real, its scaling knee found
from the run's own output, autoscaling rules set from the knee, and
budget alerts exercised against the Whiteboard's illustrative
month.

## Layout

- `loadtest/plan.json` — the step levels (concurrency 1, 2, 4, 8,
  16, 32; 60 requests per step) and the request mix (half
  fresh-food slice), stated before the run.
- `loadtest/local/run_loadtest.py` — the local load runner: the
  MLO 2.01 predict path served over HTTP on this machine, load
  raised in the plan's steps, per-step completed requests, latency
  distribution and errors recorded in `loadtest/results.json`.
- `loadtest/knee.py` — the knee rule, stated before the test: the
  first step whose p95 is at least 3 times the first step's p95
  while throughput gain over the previous step falls under
  25 percent.
- `loadtest/knee.md` — the generated knee record. In the recorded
  run the knee fell at concurrency 16 (p95 up from 80 ms at
  concurrency 1 to about 1,099 ms, throughput plateaued near
  45 requests per second on this host). These figures describe this
  teaching run on this machine, not any production deployment.
- `loadtest/azure/README.md` — the Azure form, notes only; the
  genuine difference is platform capacity.
- `scaling/rules.json` and `scaling/evaluate_rules.py` — the add
  rule (sustained 70 percent of knee throughput for 5 minutes), the
  remove rule (30 percent for 15 minutes), and a 10-minute
  cool-down after either acts; evaluated against a demonstration
  demand record, producing one add and one remove in the recorded
  run (`scaling/decisions.json`).
- `budget/budget.json` and `budget/check_budget.py` — the
  350 dollar design-target budget, alerts at 80 percent (280
  dollars) and 100 percent with a named owner, exercised against
  the Whiteboard's illustrative month (309.90 dollars, labelled
  illustrative): the 80 percent alert fires and is recorded in
  `budget/alert_record.json`; a below-the-line record alerts
  nothing.
- `tests/test_scaling_budget.py` — plan validity, the knee rule on
  synthetic tables, the scaling rules, the budget rule, the
  illustrative sum, and hash verification before load.
- `exercise.md` and `exercises/mlo-2.04/` — the Part D exercise.

## Run

```bash
python3 validate.py
```
