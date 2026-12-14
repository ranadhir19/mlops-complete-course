# Reference trace — MLO 1.03 exercise (SEALED: open only after your own attempt)

Worked example (mealkit-demand v3): serving record → registry record v3 →
run mk-run-good → params window 3, seed 42 → data snapshot
mealkit-sales-2026-w10 (content hash in the run record matches the snapshot
file) → pipeline mk-pipe-2.1, features mk-feat-1.4 → code mk-commit-77aa
(present in code_versions.json). Artefact hash in the serving record matches
the registry record. Chain complete; no break.

Offending model (mealkit-demand v4): serving record (incident week 2026-W11,
spice-box range) → registry record v4 → run mk-run-offending → params
window 2, seed 42 → code mk-commit-77aa resolves. The walk then stops:
**the run → data snapshot link is broken — the run recorded no data
snapshot.** Which data taught this model is therefore unknown, permanently:
no claim about the training data (stale feed, unquarantined corrections,
or anything else) is supported by the records, and a correct incident note
says exactly that, as unknown, rather than guessing a data or code cause.
