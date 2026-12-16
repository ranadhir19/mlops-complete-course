# MLO 2.03 Exercise — Rollout Plan for a High-Stakes Update

Part D (Tutorial) exercise for MLO 2.03, Deployment Patterns.
Everything here is fictional and invented for teaching. The full
briefs also live in `exercises/mlo-2.03/briefs.md`, the template in
`exercises/mlo-2.03/template.md`, and the reference plans — to be
opened only after your own attempt — in
`exercises/mlo-2.03/reference_plans_sealed/REFERENCE_PLANS.md`.

## The briefs

### Brief 1 — Calderbrook General (hospital triage support)

Calderbrook General is a fictional hospital group. A triage-support
model update is ready. The brief's deciding constraint: the update
may not influence any real triage decision until its suggestions
have been compared against the current version's on real
presentations, over at least 2,000 presentations, with the
comparison read by the clinical safety group. Only after that
comparison may anyone propose letting it act.

### Brief 2 — Northgate Payments (fraud scoring)

Northgate Payments is a fictional payment processor. A fraud-scoring
update needs real, acted-on transactions to prove itself — scores
nobody acts on prove nothing about loss. The brief's figures: at
most 2 percent of transactions may be exposed to the candidate at
any time; if the candidate's loss rate on exposed transactions
exceeds 1.5 times the current version's over any 30-minute window,
withdrawal must complete inside 5 minutes; the processor's fraud
operations lead owns the withdrawal decision and the trigger that
executes it.

### Brief 3 — Estuary Grid (outage prediction display)

Estuary Grid is a fictional electricity network operator. Its
control-room display is fed by an outage-prediction model. The
brief's deciding constraint: the display must be fed by exactly one
version at a time — a mixed feed is worse than either version
alone, because operators act on the picture as a whole; the
previous version must be kept ready to resume at once, in full, if
the new version misbehaves in its first shift.

## Your task

For each brief, write a rollout plan with four sections:

1. **Pattern** — chosen from the brief's deciding constraint
   (shadow, canary, or blue-green), with the cost of the other two
   patterns stated.
2. **Exposure design** — starting share or switch condition,
   promotion steps or pre-switch evidence, and windows, with
   figures labelled as design settings or targets.
3. **Judging signals** — both families (system health and decision
   quality), the brief's named slices, the comparison read, and
   the authority to act.
4. **Abort criteria and rollback** — exact thresholds, trigger
   ownership, the rollback path, and its rehearsal evidence.

## Rubric (100 points, published with the exercise)

- The pattern chosen from the brief's deciding constraint, with the
  cost of the other two patterns stated: 25. A plan that gives all
  three briefs the same pattern caps this section at half marks.
- The exposure design complete — starting share or switch
  condition, promotion steps or pre-switch evidence, windows
  stated, figures labelled as design settings or targets: 25.
- The judging signals complete — both families, the brief's named
  slices, the comparison read, and the authority to act: 25.
- The abort criteria and rollback complete — exact thresholds,
  trigger ownership, the rollback path, and its rehearsal
  evidence: 25. An abort criterion with no threshold or no rollback
  path caps this section at half marks.

**Pass mark: 70/100.**

## Redo routing

A section scoring below 18 is redone alone:

- Weak pattern choices: return to the Whiteboard's three diagrams.
- Weak exposure designs: return to Part A's staircase and the
  Whiteboard's worked share arithmetic.
- Weak signals: return to Part A's two families and MLO 1.04's
  slice discipline.
- Weak abort criteria: return to Part C's fired trigger and the
  board's rollback paths.

If the total is still below 70 after one redo, repeat the MLO 2.03
tutorial in full before attempting MLO 2.04.
