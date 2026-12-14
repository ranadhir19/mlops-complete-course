# Module 1 — Foundations: design, data and reproducibility

Runnable companion code for Module 1 of **MLOps — The Complete Course**.
Every artefact here is real, standard-library-only Python 3 that learners
can run locally at no cost. Each topic folder carries its own `validate.py`;
run `python3 validate.py` in this folder to validate all four topics.

| Folder | Topic | What runs |
|---|---|---|
| `mlo-1.01/` | ML system design and the lifecycle | Lifecycle-structured reference repo, config separated from code, entry check, structure check that fails on a mis-structured tree and passes on the correct one |
| `mlo-1.02/` | Data pipelines and feature stores | Validated ingestion with reject / quarantine / halt, tested transformations, a minimal feature store, and a point-in-time join whose leak is demonstrated when the time rule is removed |
| `mlo-1.03/` | Experiment tracking and the model registry | Self-recording run tracking (crashed runs included), an evidence-enforcing registry, a promotion check that refuses on any failed criterion, and a lineage query that names broken links |
| `mlo-1.04/` | CI/CD for ML | A five-stage local pipeline (record, code tests, data tests, train, evaluate) whose data-distribution check halts a degraded snapshot before training and whose evaluation gate refuses on a failed slice minimum |

Each topic folder also carries its Part D exercise (`exercise.md`) with a
published rubric, an explicit pass mark of 70 out of 100, and redo routing
for every failed section. All systems named are fictional composites,
written for this course.
