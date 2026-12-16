# Reference Review — SEALED (open only after your own attempt)

**Timeline.** Injection 09:12 → alert 09:47 (35 minutes:
detection waited for one full 35-minute monitoring window) →
decision 10:05 (18 minutes) → rollback and safe-mode check
10:23 (18 minutes). Exposure window: 09:12–10:23, 71 minutes,
stated once.

**Impact.** 1,420 requests served by the drifted model; 355 of
them fresh-food, the weak slice; an estimated 2,130 excess
units — an estimate, built from the stated design settings
(25 percent share, 6 units per fresh-food request), not a
measurement of harm.

**Root cause, two layers.** Trigger: the input mix shifted to
the incident shares. Conditions: detection is window-bound — no
window shorter than 35 minutes is ever evaluated, so 35 minutes
is the floor on detection lag for any full-mix shift; and the
two drift statistics disagreed (TVD crossed, PSI did not),
which the decision record handled correctly by rolling back on
the crossing that fired. **The gap note, tested:** "a shorter
window would have caught this sooner" is only partly true — a
shorter window would have shown a *partial* mix with a smaller
TVD that might not have crossed the 0.20 line at all; the real
gap the record proves is that no partial-window evaluation
exists, so early, weaker evidence is never even computed. The
record's thin section is also named: who else was paged at the
decision beat is not recorded.

**Corrective actions, ordered by exposure removed.** (1) Add a
partial-window drift evaluation at 10 minutes with a lower,
ticket-severity line — owner: model owner; evidence: the next
game-day's record showing a ticket before the page. (2) Record
the page list in the decision beat — owner: duty holder;
evidence: the next incident record's decision section.
(3) Rehearse the rollback quarterly — owner: service owner;
evidence: drill records in the audit pack. **One sentence to
the owner:** the model did not fail us; our window decided how
long we would not know, and that is now a stated choice with a
ticket line inside it.
