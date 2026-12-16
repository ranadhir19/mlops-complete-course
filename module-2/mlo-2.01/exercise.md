# MLO 2.01 Exercise — Choose and Defend the Serving Shape for Three Product Briefs

Part D (Tutorial) exercise for MLO 2.01, Packaging and Serving.
Everything here is fictional and invented for teaching. The full
briefs also live in `exercises/mlo-2.01/briefs.md`, the deliverable
template in `exercises/mlo-2.01/template.md`, and the reference
defences — to be opened only after your own attempt — in
`exercises/mlo-2.01/reference_defences_sealed/REFERENCE_DEFENCES.md`.

## The briefs

### Brief 1 — PedalPost (courier delivery promise)

PedalPost is a fictional courier network. When a customer pays at
checkout, PedalPost shows a delivery promise on the confirmation
screen. The brief's figures: the promise must appear within
2 seconds of the customer pressing pay, or the sale is lost; the
promise is computed from the network's current state — van
positions and loads that change minute by minute; a promise computed
from data more than 5 minutes old is wrong often enough that
PedalPost refunds about 4 in every 100 such orders. About 900
promises are made on a busy day.

### Brief 2 — Fernbrook (garden-centre stocking)

Fernbrook is a fictional garden-centre chain. Each store's stocking
plan for the week is written once, on Sunday night. The brief's
figures: all sales data for the week is complete by Sunday 18:00;
the plan must be on the store manager's screen by Monday 06:00;
nothing in the plan changes during the week it covers; a plan one
day late costs a full day of the week's sales rhythm, and a plan
computed in 10 minutes is worth no more than the same plan computed
in 10 hours, because both arrive before Monday 06:00.

### Brief 3 — Harbourline (transit crowding boards)

Harbourline is a fictional bus operator. Its platform boards show a
crowding estimate for the next buses. The brief's figures: every
bus reports its position and load every 15 seconds; the boards
refresh every 30 seconds; an estimate built from data more than
1 minute old misleads passengers often enough that Harbourline's
own standard forbids showing it; the estimate for a stop is always
the same question — what is true at this stop right now.

## Your task

For each brief, produce one document with five sections:

1. **Budgets** — the latency and freshness budgets, extracted from
   the brief's own figures, in its own numbers.
2. **Shape choice, with flip condition** — the serving shape
   (online, batch, or streaming) those budgets force, and the
   written condition that would overturn the choice.
3. **Contract** — the serving contract for that shape: fields,
   model version on every answer, and error behaviour.
4. **Failure behaviour** — what callers see when the shape fails,
   and what the system does instead.
5. **Rejected shapes** — each rejected shape dismissed from the
   brief's figures, not from slogans.

## Rubric (100 points, published with the exercise)

- Budgets extracted faithfully from the briefs, in their own
  figures: 25.
- Shape choices that follow from those budgets, each with its flip
  condition stated: 25.
- Contracts complete — fields, model version on every answer,
  error behaviour stated for each shape: 25. A contract that omits
  the model version on any answer caps this section at half marks.
- Failure behaviour and rejected shapes defended from the briefs'
  figures rather than slogans: 25.

**Pass mark: 70/100.**

## Redo routing

A section scoring below 18 is redone alone:

- Weak budgets: return to the briefs and to Part B's two axes
  (latency and freshness), and re-extract the figures.
- Weak shape choices: return to Part B's placement argument and
  redo the choice from the budgets.
- Weak contracts: return to Part A's four promises and Part C's
  tested clauses, and rewrite the contract.
- Weak failure and rejection sections: return to Part B's
  failure-mode lines for each shape and rewrite from the figures.

If the total is still below 70 after one redo, repeat the MLO 2.01
tutorial in full, and attempt the rest of Module 2 only after a
passing self-score.
