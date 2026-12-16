# Capstone 2 — Ship It Safely

The Module 2 capstone: compose packaging, compression, deployment
and scale into one production-shaped release of the reference
service, against a starter with three planted failures.

- `brief.md` — the capstone brief and deliverables.
- `rubric.md` — the published rubric (four sections of 25, pass
  mark 70/100, no section below half, per-section redo routing,
  and the hard rule that a rollback claimed but not shown firing
  scores zero in operational evidence).
- `starter/` — the provided material, deliberately not safe to
  ship: a contract fault (a request missing `promotion_uplift` is
  silently defaulted and answered instead of refused), a
  compression trap (the report carries only the overall error,
  which passes its stated line while the fresh-food slice regresses
  past its stated maximum), and a disarmed rollback (the canary
  trigger's `armed` flag is false, so a breaching candidate is
  watched and nothing withdraws it).
- `reference_solution/` — the worked solution, with `validate.py`
  proving: the contract refusal works; the compression decision is
  measured including the fresh-food slice (the trap variant is
  rejected on the slice line, the int8 variant from MLO 2.02 is
  adopted on the full table); and the rollback trigger fires on a
  deliberate breach and restores the champion.

Run:

```bash
python3 validate.py
```
