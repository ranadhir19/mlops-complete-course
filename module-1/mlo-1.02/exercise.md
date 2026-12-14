# MLO 1.02 Exercise — Audit a Pipeline for Its Three Silent Doors

**Part D of MLO 1.02.** Work from `exercises/mlo-1.02/` in this
folder: `pharmacy_pipeline.py` is a complete, runnable pipeline for
a fictional community pharmacy chain, forecasting daily demand for
a small set of seasonal lines so orders can be placed two days
ahead. It validates (a little), it transforms, it builds features,
it joins them. It also lets bad data in silently in exactly three
places — one at the boundary, one in a transformation, one in
time. Finding all three, with evidence, is the exercise.

## The audit method

Read the pipeline in the order data flows. At each step ask: what
does this step trust without checking? The tutorial works one
harmless weakness end to end as the example of the method — the
claim a step makes, the input it actually accepts, the check that
is missing. That weakness is **not** one of the three doors, and
reporting it as one costs audit-discipline marks.

## What counts as a finding

Not a suspicion — a demonstration. For each door, your audit must:

1. name the step where bad data enters;
2. show a concrete input (build it from the record shapes in the
   pipeline's docstring) that passes through when it should not;
3. state the downstream harm in the pharmacy system's own terms
   (what happens to the order placed two days ahead, and to the
   shelves after that);
4. write the smallest check that closes the door, placed at the
   earliest point that protects downstream consumers — a fix placed
   after training data is built protects nothing.

A door named without a demonstrating input earns at most one third
of that door's marks, by rule.

## Rubric (100 points, published with the exercise)

| Section | Points | What earns them |
|---|---|---|
| Boundary door | 30 | Found, demonstrated with a concrete input, downstream harm stated, smallest closing check written and placed at the boundary |
| Transformation door | 30 | Found, demonstrated with a concrete input, downstream harm stated, smallest closing check written and placed in the transformation |
| Time door | 30 | Found, demonstrated with a concrete input, downstream harm stated, smallest closing check written and placed in the join — describing it as a modelling problem instead of a join problem loses the placement credit |
| Audit discipline | 10 | Findings stated as demonstrations, fixes at the earliest protective point, and no style flaw (including the tutorial's worked-example weakness) reported as a data door |

## Pass mark and redo routing

**Pass mark: 70 of 100.** Self-score against the rubric first,
then open the sealed reference audit in
`exercises/mlo-1.02/reference_audit_sealed/` and compare. Route
your redo by the section that fell short — redo only that section,
then re-score the whole audit:

- **Boundary section below 20 of 30** — redo: re-read Part A on
  validation at the boundary (the five contract families), re-run
  the reference pipeline in this folder on the faulty fixture, then
  re-audit only the pharmacy pipeline's ingestion step and resubmit
  that section.
- **Transformation section below 20 of 30** — redo: re-read Part A
  on transformations as tested code, work the transformation tests
  in `tests/test_transformations.py` until you can state each
  function's input and output contract, then re-audit only the
  transformation step and resubmit that section.
- **Time section below 20 of 30** — redo: re-read Part B (the
  point-in-time timeline), run `tests/leak_demo.py` and
  `tests/test_point_in_time.py` and explain in one paragraph why
  the naive join's answer was impossible at decision time, then
  re-audit only the join and resubmit that section.
- **Audit discipline below 7 of 10** — redo: rewrite each finding
  as a demonstration (input, observed pass-through, harm, closing
  check) using the tutorial's worked example as the template, and
  remove any style flaw reported as a door, then resubmit the full
  audit.
- **Total below 70 after one section redo** — repeat the full
  exercise from a fresh read of the pipeline before opening the
  reference audit again; a second full attempt is the route, not a
  third partial patch.

## Submission

The audit goes in your own fork, one section per finding, in the
order boundary, transformation, time, with the demonstrating input
for each door included as runnable code or an exact record.
