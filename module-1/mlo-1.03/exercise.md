# MLO 1.03 Exercise — Trace the Offending Model Using Only Registry Records

## The situation

A fictional meal-kit company sells weekly recipe boxes. Its demand
forecasts for one product line — the spice-box range — went badly
wrong in one week (2026-W11). You are handed the records, and only
the records: no training machine, no team chat, no one's memory.
The exercise is whether the records alone can convict or clear the
model.

## The material

In `exercise_data/mealkit/`:

- `serving_records.json` — the serving record for the incident week
  (the offending forecasts) and for a second, harmless model.
- `registry/mealkit-demand/` — the registry records for versions v3
  (the harmless model) and v4, each with its stage history.
- `runs/mealkit-window-study/` — the run records the registry points
  to.
- `snapshots/` and `code_versions.json` — the data snapshots and the
  known code versions, so links can be verified independently.
- `artefacts/` — the model artefacts, so a recorded artefact summary
  can be checked against what serving actually loaded.

## The method (worked in the tutorial on the harmless model)

Start from the serving record. Name the registered version. Follow
the version to its run; the run to its parameters and metrics; and
from the run down both input arrows — data snapshot and code commit —
verifying each link against an independent check where one exists:
the snapshot's content hash, the commit's presence in the known code
versions, the artefact hash the serving system actually loaded.
The tutorial works the v3 trace end to end. The offending model's
trace is yours to walk.

## Your task

Starting from the incident week's serving record alone:

1. Trace the offending model back through the registry to its run,
   parameters, data snapshot and code commit, verifying each link
   where an independent check exists, and citing the record each
   link came from.
2. Identify the one broken link in the chain. Exactly one link is
   broken, and it is discoverable from the records alone.
3. Write the incident note the records support — including,
   explicitly, what cannot be known. A trace that reaches a link it
   cannot verify must say so at that link: an honest stop scores; a
   confident invention does not.

Use one section per link (version, artefact, run, parameters and
metrics, data snapshot, code commit), then the incident note.

## Rubric (100 points, published with the exercise)

| Section | Points | What earns them |
|---|---|---|
| 1. Chain walked to the run | 25 | Every link from serving record to run named, with the record it came from cited |
| 2. Both input arrows resolved | 25 | Data snapshot and code commit each resolved, with their independent checks performed (content hash recomputed or compared; commit found in the known code versions) |
| 3. Broken link located | 25 | The broken link located exactly, and the unanswerable question it creates stated in the incident note |
| 4. Trace discipline | 25 | Artefact hash checked against the serving record; no claim made beyond what the records support; "unknown" stated as unknown, never guessed at as a data problem or a code problem |

By rule: a link asserted without its record cited earns at most one
third of that section's marks.

## Pass mark and redo routing

**Pass mark: 70 of 100.** Score yourself against the rubric first,
then open the sealed reference trace in `exercise_reference/` and
compare.

If you score below 70, redo only the sections you failed, as follows:

- **Failed Section 1 (below 15/25):** re-walk the worked v3 trace in
  the tutorial, writing each link and its source record as you go;
  then redo the offending trace from the serving record, without
  looking at your first attempt.
- **Failed Section 2 (below 15/25):** redo the two input-arrow checks
  by hand — recompute the snapshot content hash from the snapshot
  file and look the code version up in `code_versions.json` — for
  the worked model first, then for the offending model, and record
  what each check actually showed.
- **Failed Section 3 (below 15/25):** list every link in the
  offending chain and mark each one verified, failed, or absent,
  using only the records; the link you cannot mark verified is your
  answer — rewrite the incident note around exactly that link and
  the question it leaves unanswerable.
- **Failed Section 4 (below 15/25):** rewrite the incident note
  deleting every sentence the records do not directly support, and
  replace each deleted claim with either its supporting record or
  the word "unknown"; check the artefact hash against the serving
  record explicitly and say that you did.

After a redo, re-score the redone sections only; your exercise score
is the sum of your best section scores. If a redone section still
falls below its redo threshold, repeat that section's routing once
more before moving to MLO 1.04 — MLO 1.04's CI gates assume you can
read these records by hand.

## The three near-misses that cost marks

- Tracing to the run and stopping, as if the run were the origin
  rather than a middle link.
- Trusting the registry's recorded artefact hash without checking it
  against what serving actually loaded.
- Reporting the broken link as a data problem or a code problem when
  the records can only support "unknown".
