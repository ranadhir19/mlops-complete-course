# Capstone 1 — published rubric (planning document §6 framework)

Graded on the course's capstone framework: four sections of 25.
**Pass mark: 70/100, no section below 12.5.** Redo routing is in
`brief.md`.

| Section | 25-mark basis |
|---|---|
| System design quality (25) | Project structure separates code, config, data and artefacts with a reason per boundary (10); the lifecycle stages the project covers are named with an owner each (8); the promotion criteria are stated before the results, not fitted after them (7) |
| Implementation correctness (25) | Boundary validation removes the duplicate and quarantines the negative row, with both counts reported (9); the point-in-time join provably excludes the future revision and includes it once it becomes available (9); training is deterministic — two runs, one artefact hash (7) |
| Operational evidence (25) | The promotion gate is shown **passing** on the honest run with its output captured (8); shown **refusing** on a failed fresh-slice minimum while the headline metric is free to pass (9); shown **refusing** on incomplete lineage (8). A gate claimed but not shown firing scores 0 in this section regardless of other marks (planning §6) |
| Governance and documentation (25) | Run record carries code version, both data hashes, parameters, both metrics and artefact hash (10); lineage from the registered model back to data and code is walkable from records alone (8); README maps the project to the four §2 principles and judges the starter's MAE honestly (7) |

**Reference benchmark (from the course's own run, 2026-12-14):**
starter MAE 12.25 with the leaking join; reference run — 38 rows in,
36 clean, 1 duplicate removed, 1 quarantined; overall MAE 2.75,
fresh-slice MAE 3.5; model registered only after the rebuild check
reproduced artefact hash 7a5e8e68a1d04386. A learner's numbers may
differ with a different, argued model; the criteria and the
evidence standard may not.
