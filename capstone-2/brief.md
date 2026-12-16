# Capstone 2 — Ship It Safely (Brief)

The Module 2 capstone of MLOps — The Complete Course. It composes
MLO 2.01–2.04 into one production-shaped deliverable built on the
course's reference system, the fictional retailer whose demand
model (retailer-demand 1.0.0, artefact hash 7a5e8e68a1d04386,
recorded overall MAE 2.75 and fresh-food slice MAE 3.5) you have
carried since Module 1. All systems are fictional composites
created for teaching.

## What you are given

In `starter/`: the registered Capstone 1 model as data and a
registry record; a serving skeleton on the MLO 2.01 shared predict
path; a compression script; a canary configuration and monitor; a
load-test harness pointer (the MLO 2.04 build). The starter is
deliberately not safe to ship: **three failures are planted in it**
and finding, demonstrating and curing them is the capstone.

1. A **contract fault** — somewhere in the serving path, a request
   that should be refused is answered instead.
2. A **compression trap** — the compression reporting can declare a
   variant acceptable while a slice that matters has regressed past
   its stated maximum.
3. A **disarmed rollback** — the canary machinery watches a
   candidate, but nothing guarantees traffic returns to the current
   version when the candidate breaches its ceiling.

## What you deliver

1. A versioned bundle verified against the registry hash.
2. One shared predict path through a local REST API and a batch
   scorer, with contract tests including the malformed-input
   refusal — the refusal demonstrated, not asserted.
3. A compression report: size, overall error and fresh-food slice
   error for the original and each variant, ending in an adopt,
   adapt or reject decision argued from the numbers. The stated
   maxima are: overall MAE at most 5.0, fresh-food slice MAE at
   most 4.03.
4. A canary deployment of a candidate version, run locally (two
   instances behind a traffic-splitting router) and specified for
   Azure step by step, every Azure step naming its local
   equivalent.
5. A demonstrated rollback: one continuous run in which a
   deliberate threshold breach fires the trigger, the candidate
   share returns to zero, version 1.0.0 serves, and an incident
   record is written.
6. A load test with stated load levels and measured results (the
   MLO 2.04 build may be reused).
7. A cost-and-scaling plan from stated illustrative unit prices,
   with autoscaling rules and budget alerts set from the load-test
   evidence.

## Assessment

Graded on the framework in `rubric.md`: four sections of 25,
**pass mark 70/100, no section below half**, per-section redo
routing. Hard rule: **a rollback claimed but not shown firing
scores zero in operational evidence**, regardless of other marks.

Submit your work before reading `reference_solution/`.
