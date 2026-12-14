# MLO 1.01 Exercise — Design a New Product on One Page

Part D (Tutorial) exercise for MLO 1.01, ML System Design and the
Lifecycle. Everything in this exercise is fictional and invented for
teaching.

## The brief

A fictional regional bakery chain wants help with a daily decision.
Near closing time, each store must decide which perishable lines to
mark down, and by how much, so that less food is wasted without
teaching regular customers to simply wait for the discount before
buying at full price.

The brief deliberately leaves three things open, and filling them in
with stated assumptions is part of the exercise, not a flaw in it:

- how often, exactly, the decision is made, and by whom or by what;
- what a wrong markdown costs in each direction — marking down too
  early or too deeply, versus not marking down enough or at all;
- what data exists at the moment the decision is made.

## Your task

Produce a one-page system design and lifecycle map for the brief,
using the five-section template below. Every budget must be a number
or an explicitly flagged assumption. Every lifecycle stage must have
a named owner role, and every stage that can fail must have a named
fallback.

### The five-section template

1. **Decision** — the decision the prediction drives, who or what
   makes it, when it is made, and the price of being wrong in each
   direction.
2. **Budgets** — freshness, latency, throughput, cost and
   availability, each as a number or a flagged assumption, each
   consistent with section 1.
3. **Serving shape, with flip condition** — batch or online, argued
   from the decision rhythm in section 1, plus the written condition
   that would reopen the decision.
4. **Lifecycle, with owners** — all seven stages (data, train,
   evaluate, register, deploy, monitor, retrain) drawn as a loop,
   an owner role under each stage, and the feedback paths marked.
5. **Fallbacks** — for each stage that can fail, what happens
   instead, named in advance rather than improvised on the day.

A design that names a model or an algorithm anywhere loses the first
section's marks by rule. This exercise grades design, not model
selection.

### Companion task (ungraded): grade your Introduction audit

Hold the one-page audit you wrote for the Introduction — the four
questions about your own served model — against the lifecycle loop
from section 4. For each question, name the concrete artefact that
answers it, or admit plainly that no such artefact exists yet:

1. Where does the data come from, and what if it is late?
2. Could you rebuild the serving model from records alone?
3. What would notice a quiet halving of quality, and when?
4. What exactly would you do to roll back in five minutes?

## Rubric (100 points, published with the exercise)

| Section | Points | What earns the marks |
|---|---|---|
| 1. Decision and error prices | 25 | The decision, its rhythm and both error directions are stated, with a price or a flagged assumption for each direction. Naming a model or algorithm anywhere scores zero for this section. |
| 2. Budgets | 25 | All five budgets present, each a number or a flagged assumption, and none contradicting the decision rhythm in section 1. |
| 3. Serving shape | 20 | Batch or online argued from the decision rhythm, and a flip condition written down that would genuinely reopen the decision. |
| 4. Lifecycle | 20 | All seven stages present as a loop, an owner role per stage, feedback paths marked, and a fallback named for each stage that can fail. |
| 5. Assumptions | 10 | Every gap the brief left open is either resolved or explicitly flagged as an assumption. Hidden assumptions score zero here. |

## Pass mark and redo routing

**Pass mark: 70 out of 100.** Score your page against the rubric
first, then compare it with the reference material your instructor
or the course repository provides for this exercise.

If your total is below 70, do not redo the whole page. Redo only the
sections below the standard, using this routing:

| If this section fell short | Redo | Revisit first |
|---|---|---|
| 1. Decision and error prices (below 15 of 25) | Rewrite section 1 only: state the decision, its rhythm and both error prices before anything else. | MLO 1.01 Part 1 (Learning Session), the requirements-before-models segment. |
| 2. Budgets (below 15 of 25) | Rewrite section 2 only: give every budget a number or a flagged assumption and check each against section 1. | MLO 1.01 Part 1, the five-budgets segment. |
| 3. Serving shape (below 12 of 20) | Rewrite section 3 only: re-argue batch versus online from the decision rhythm and write the flip condition in one sentence. | MLO 1.01 Part 1, the batch-versus-online segment. |
| 4. Lifecycle (below 12 of 20) | Redraw section 4 only: seven stages as a loop, owner per stage, fallback per fallible stage. | MLO 1.01 Part 2 (Whiteboard), the lifecycle loop and owners segments. |
| 5. Assumptions (below 6 of 10) | Add an assumptions list to the page: one line per gap in the brief, each marked as resolved or assumed. | MLO 1.01 Part 4 (this Tutorial), the segment on the brief's deliberate gaps. |
| Companion audit task | Rewrite the audit answers that name no artefact: replace each with the artefact's name, or the plain admission that it does not exist. | The Introduction lesson and its entry-contract exercise. |

After a redo, re-score only the redone sections. Your new total is
the original scores for untouched sections plus the new scores for
redone sections. A second score below 70 on the same section means
the gap is in the underlying lesson, not the page: work through the
revisit lesson in the routing table in full before a third attempt.

## How this topic maps to the course's four principles

The planning document states the four principles every topic in this
course is derived from. MLO 1.01 maps to them as follows.

1. **Reproducibility.** The design is written down before anything is
   built: budgets in a configuration file, data as named references
   with versions, and a registry record that must name code, data,
   parameters and evaluation before a candidate counts as
   registered. A system designed this way can be rebuilt from its
   records; one held in conversation cannot.
2. **Test-or-monitor.** Every claim the design makes is paired with
   the mechanism that would catch it being wrong: the structure
   check can fail, the evaluation gate can fail, and the monitoring
   stage has a named home and owner from day one, before it has any
   signals. Nothing in the design is trusted merely because it was
   agreed.
3. **Deployments as experiments.** The serving shape is a recorded
   decision with a written flip condition, and the fallback is named
   in advance. Changing how the system serves is therefore a
   deliberate, reviewable change to a stated hypothesis about the
   decision rhythm — not a quiet reversal by whoever builds the
   next feature.
4. **One lifecycle.** The seven stages are one loop in one
   repository tree, drawn once on the whiteboard and given one home
   per stage on disk, with an owner per stage and contracts on the
   arrows between them. Later topics deepen individual stages; none
   of them invents a second, separate lifecycle beside this one.
