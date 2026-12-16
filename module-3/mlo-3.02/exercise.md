# MLO 3.02 Exercise — Design the Retraining Policy (Sableport Screening)

Part D (Tutorial) exercise for MLO 3.02. The provided system in
full is in `exercises/mlo-3.02/system.md`, the four-section
policy template in `exercises/mlo-3.02/template.md`, and the
reference policy — sealed, attempt first — in
`exercises/mlo-3.02/reference_policy_sealed/REFERENCE_POLICY.md`.
All figures are provided exercise material for the fictional
system, stated as such.

## Your task

Design Sableport Screening's retraining policy: every trigger
with signal, threshold, owner and allowed action; the gated
pipeline and fair champion–challenger evaluation; the defence
that stops the model's own scores from deciding the labelled
set, including the handling of the already biased historical
data; the verification that would prove the defence is working;
then read the policy across one stated year of operation.

## Rubric (100 points, published with the exercise)

- Trigger table complete, with signals, thresholds, owners and
  forbidden uses stated: 25. A policy that computes its
  performance trigger naively from labelled rows caps this
  section at half marks.
- Pipeline and evaluation design sound, with one window, slice
  minimums, a stated margin and named promotion authority: 25.
- Loop-poisoning defence correct in mechanism and concrete in
  collection change, historical handling and verification: 25.
  A defence whose main collection change is more inspection of
  high-scored containers caps this section at half marks.
- The policy read across one stated year, with its training and
  inspection costs, its riskiest decision and one justified
  monitoring change: 25.

**Pass mark: 70/100.**

## Redo routing

A section scoring below 18 is redone alone:

- Weak triggers: return to the Whiteboard's policy fields.
- Weak evaluation: return to Part A's fair-comparison rules.
- Weak defence: return to the tutorial's method.
- Weak year read: return to Part C's records.

If the total is still below 70 after one redo, repeat the
MLO 3.02 tutorial in full.
