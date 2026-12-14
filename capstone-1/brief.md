# Capstone 1 — From notebook to a registered, reproducible model

**Closes Module 1 of MLOps — The Complete Course.** You are given a
notebook model for the course's fictional retailer demand-forecasting
service. It runs, and it prints a number. Your job is to rebuild it
as engineering: a structured project, a validated data pipeline, a
point-in-time-honest feature, tracked runs, a registered model with
complete lineage, and a promotion gate that can fail — and to prove
each of those with output a reviewer can re-run, not with claims.

All systems and data here are fictional composites, invented for
this course. Everything runs locally with the Python 3 standard
library, at no cost.

## What you are given (in `starter/`)

- `notebook_model.py` — the notebook model, exported as one flat script.
- `data/sales_raw.csv` — 38 rows of raw weekly sales for two stores
  and two product families, weeks 1–9 (week 8 is the evaluation week).
- `data/promotions.csv` — promotion uplifts with a revision number
  and the week each revision became available.

Run the starter first, from the `starter/` folder:
`python3 notebook_model.py`. Record its printed MAE. You will be
asked what that number is worth.

## The three planted faults (find them, prove them, fix them)

The starter contains at least these faults — the capstone's
injected failures, per the course benchmark's complexity rule:

1. **A leaking join.** The promotion table is joined by newest
   revision anywhere in the file, including a revision that was
   not available when the forecast had to be made. Prove it with
   the affected store and family, the two uplift values, and the
   forecast error each produces.
2. **Unvalidated input.** The raw sales file contains a duplicate
   row and a row with negative units. The starter trains on both.
   Your pipeline must remove the duplicate, quarantine the invalid
   row, and report both counts — silently absorbing either is a fail.
3. **No memory.** The starter overwrites an unversioned model file
   and writes no run record: no code version, no data version, no
   parameters, no artefact identity. A reviewer cannot rebuild its
   model from records, because there are none.

## What you must deliver

A project (structure of your choosing, argued in your README) that:

1. Validates the raw sales file at the boundary and reports what
   it removed or quarantined (MLO 1.02).
2. Applies the promotion uplift with a point-in-time rule: a
   forecast for week W, decided at the start of week W, may only
   use revisions available at or before week W − 1 (MLO 1.02).
3. Trains deterministically and writes a run record for every run
   — code version, data version (a content hash of each input
   file), parameters, metrics overall and for the fresh-food
   slice, and an artefact hash (MLO 1.03).
4. Registers the model only through a promotion check that passes
   on records alone: overall MAE at or below 6.0, fresh-slice MAE
   at or below 6.0, lineage complete, and a rebuild from the
   recorded inputs reproducing the same artefact hash (MLO 1.03/1.04).
5. Includes tests that show the gate **refusing** — once on a
   failed slice minimum and once on incomplete lineage — not only
   passing. A gate that is claimed but never shown firing fails
   the operational-evidence section of the rubric outright.
6. A README that maps your project to the course's four principles
   (planning document §2) and states, in one paragraph, what the
   starter's printed MAE was actually worth and why.

## Pass mark and redo routing

**Pass mark: 70 out of 100** on the rubric in `rubric.md`, with no
section below half its marks. Redo routing: a failed **system
design** section redoes MLO 1.01 and resubmits the structure and
README; a failed **implementation** section redoes MLO 1.02–1.03
and resubmits the pipeline and registry code; a failed
**operational evidence** section redoes MLO 1.04 and resubmits the
tests showing the gate firing; a failed **governance** section
redoes MLO 1.03 and resubmits the run record and lineage. One redo
per section is included; the reference solution
(`reference_solution/`) is opened only after your first submission
is scored.

## Honesty rules

Your numbers must come from your runs. Do not copy the reference
solution's structure, code, or wording — it exists so a reviewer
can verify that the brief is completable as specified, and so you
can compare approaches after scoring. Borrowed ideas from any
source are cited; borrowed expression is a defect.
