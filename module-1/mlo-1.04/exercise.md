# MLO 1.04 Exercise (Part D) — Write the Gate Criteria for a Model Update

## The situation (all fictional, invented for this exercise)

A fictional bike-share operator stocks every station each morning
using a demand model. A proposed update retrains that model on a
longer history and adds a weather feature. The update's team says
it is better. You are the person who writes the gate it must pass
— not the code, the **criteria**, and the evidence each criterion
needs before anyone is allowed to believe it.

Material you work from (described here in full; work the exercise
from these figures):

- **Champion's recorded behaviour** on the operator's honest
  evaluation set: overall MAE 6.2 bikes per station-morning;
  morning-peak slice (06:00–09:00) MAE 8.4; wet-weather slice
  MAE 9.1; weekend slice MAE 5.0.
- **Costs of being wrong:** an empty station loses an estimated
  14 rentals that morning; an overstocked station costs one
  rebalancing-van visit, valued at roughly a third of the lost
  rentals from one empty station. Being wrong at the morning peak
  is therefore the expensive direction.
- **The longer history** reaches back across a period in which the
  operator changed how a "docked" bike was counted — a definition
  change of exactly the kind a data criterion exists to catch.
- **The update's own summary** claims overall MAE 5.5. Its claims
  are claims, not evidence.

## The task

Write the complete gate criteria for this update. Every criterion
is written as **four fields**:

1. **Claim** — what is being checked, in one sentence.
2. **Threshold and its derivation** — the number, and where it
   came from: the champion's recorded behaviour above and/or the
   provided costs. A bare number with no derivation earns at most
   one third of its section's marks.
3. **Evidence** — the inspectable record that would satisfy the
   criterion, named and located (for example: a gate report on a
   named evaluation set, with the slice reported separately).
   A person's assurance is not evidence.
4. **Failure action** — what happens on failure (for example:
   refusal, with the report filed in the run record). Any waiver
   path must itself be a recorded, reviewed decision — never a
   silent skip.

Your criteria must span **all three surfaces**:

- **Code** — at least one criterion the code tests must carry:
  what must not change in the pipeline's behaviour for this
  update to be safe.
- **Data** — at least one criterion the data tests must carry:
  what the longer history must be shown to satisfy before it is
  trusted, given the definition change hidden in it.
- **Model** — headline, champion comparison, and the slices the
  provided costs point at (the costs are slice-shaped; an
  average-only gate repeats the green-build mistake).

A criterion the pipeline of Parts B and C could not implement as
written earns at most half its marks, by rule.

Worked example (one criterion, in full — the rest are yours):

| Field | Value |
|---|---|
| Claim | The candidate is no worse than the champion on the morning-peak slice. |
| Threshold & derivation | Slice MAE at most 8.4 — the champion's recorded morning-peak MAE — because an empty station at peak costs about three times a rebalancing visit, so peak regression is the expensive direction and no tolerance is granted on this slice. |
| Evidence | Gate report on the named honest evaluation set, morning-peak slice reported separately, filed in the candidate's run record. |
| Failure action | Refusal. The candidate is not registered; the gate report is filed and the update returns to its team with the slice line cited. |

Near-misses that cost marks: a threshold copied from the update's
own summary (the candidate grading its own exam); an average-only
gate when the costs are slice-shaped; evidence stated as a
person's assurance.

## Rubric (100 points) and pass mark

| Section | Points |
|---|---|
| Coverage across the three surfaces, no surface carried by a single token criterion | 25 |
| Thresholds derived from the champion's recorded behaviour and the provided costs, derivation shown | 25 |
| Evidence specified per criterion as an inspectable record, named and located | 25 |
| Failure actions and waiver discipline on every criterion | 25 |

**Pass mark: 70 / 100.** Self-score against this rubric first,
then compare with your instructor's or the course's reference
gate if one is provided for your cohort.

## Redo routing — if a section fails, redo only that section

- **Coverage below 18/25:** add the missing surface's criterion —
  re-read Part A on the three test surfaces, then rewrite. Do not
  redo sections that passed.
- **Thresholds below 18/25:** re-derive each bare number from the
  champion figures and cost figures above, showing the arithmetic
  in the derivation field; re-check the worked example's pattern.
- **Evidence below 18/25:** replace every assurance with a named,
  located record (which report, on which set, filed where); if
  you cannot name the record, the criterion is not yet writable —
  return to Part B's enters/checks/evidence lines.
- **Failure actions below 18/25:** give every criterion an
  explicit failure action and make any waiver a recorded,
  reviewed decision; a criterion with no failure action is a
  hope, not a gate.
- **Total below 70 after one redo:** repeat Part D in full, then
  attempt Capstone 1 only after a passing self-score — the
  capstone applies this exact skill to the whole reference system.

## How this exercise maps to the course's four principles

Reproducibility (criteria are versioned records, re-derivable from
the champion pack); test-or-monitor (every criterion names its
test surface or is honestly out of scope); deployments as
experiments (the candidate is judged only against the champion);
one lifecycle (this gate is the same lifecycle gate as Parts B
and C, applied to a new system — the transfer the topic exists
to teach).
