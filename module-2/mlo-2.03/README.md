# MLO 2.03 — Deployment Patterns: The Canary, Run Locally

Candidate retailer-demand 1.1.0 canaried against champion 1.0.0 at
the design setting of 5 percent, with an automated rollback trigger
that fires on a real breached threshold in a real run.

## Layout

- `deploy/canary.json` — the traffic shares per version, the
  promotion staircase (5, 25, 50, 100 percent), and the rollback
  trigger (candidate error rate over a 20-request window, ceiling
  0.10, withdrawal act), all as readable configuration. Shares and
  thresholds are design settings, stated before traffic moves.
- `deploy/local/service.py` — the two local service instances. Both
  artefact hashes are recomputed and verified against
  `data/registry_records.json` before any split is applied.
- `deploy/local/router.py` — the deterministic traffic split (the
  local reverse proxy's routing rule as plain code, so a run can be
  replayed exactly).
- `deploy/trigger.py` — the automated rollback trigger.
- `deploy/local/run_deployment.py` — the full run: a healthy phase
  (candidate serves its share, no errors, no firing), a breach
  phase (the candidate's injected fault drives its error rate to a
  measured 0.30 over the window, against the 0.10 ceiling — the
  trigger fires, the share is rewritten to zero), and an
  after-phase (100 of 100 requests answered by the champion). The
  run writes `deploy/local/run_record.json`.
- `deploy/azure/README.md` — the Azure form of the same deployment,
  step by step, each step naming its local equivalent. Notes only;
  the runnable proof is local.
- `tests/test_deployment.py` — staircase validity, hash
  verification, the contract on both versions, the trigger firing
  on a breach and not below the ceiling, and 100 percent champion
  traffic after a firing.
- `exercise.md` and `exercises/mlo-2.03/` — the Part D exercise.

## Run

```bash
python3 validate.py
```
