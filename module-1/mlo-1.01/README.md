# MLO 1.01 — ML System Design and the Lifecycle

Module 1, topic 1 of MLOps — The Complete Course. This folder is the
runnable companion material for the topic's Coding Session (Part C)
and Tutorial exercise (Part D, in `exercise.md`).

The reference system is a demand-forecasting service for a fictional
retailer — a composite invented for teaching. It forecasts next-week
demand per store and per product family so weekly replenishment
orders can be placed in time. No real system, data or employer is
described anywhere in this folder.

## What is here

- `reference_system/` — one folder per lifecycle stage: `data/`
  (references and schemas only, never raw data), `training/`,
  `evaluation/`, `registry/`, `serving/`, `monitoring/` and
  `retraining/`. The last two are present from the start and empty
  of code by design, so every stage has a home before it has code.
- `config/design_budgets.json` — the design budgets from the Learning
  Session (freshness, schedule, latency, throughput, cost, fallback)
  plus the batch serving decision and its flip condition, kept in
  configuration so a budget change is a reviewed config change,
  never a code edit buried in a training script.
- `introduction/entry_check/entry_check.py` — the learner entry
  check first specified in the course Introduction, built for real:
  Python version, Git present, and a served-model project folder
  containing an evaluation report, printed as a pass-or-gap list.
- `structure_check.py` — enforces the tree's two structural rules:
  every required folder and file exists, and no raw data file sits
  under `reference_system/data/`.
- `tests/test_mlo_1_01.py` — the test suite, standard library only.
- `validate.py` — runs the structure check and the test suite;
  exit 0 only when both pass.
- `exercise.md` — the Part D bakery-markdown exercise, with its
  published rubric, pass mark and redo routing.

## Run it

    python3 validate.py
    python3 structure_check.py
    python3 introduction/entry_check/entry_check.py --project-dir /path/to/your/served-model-project
    python3 reference_system/training/train.py
    python3 reference_system/serving/batch_score.py

Python 3.9 or newer, standard library only. Nothing here needs a
network connection, a cloud account or a paid tier.

## How this topic maps to the course's four principles

See the mapping section at the end of `exercise.md`; the same mapping
applies to the code here. In short: the tree is built so a run can be
rebuilt from records (reproducibility), every rule that matters is a
check that can fail or a signal definition with a home
(test-or-monitor), the batch serving shape is recorded with the
condition that would reopen it (deployments as experiments), and the
seven stages live in one tree with one owner named per stage (one
lifecycle).
