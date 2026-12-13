# Introduction — MLOps — The Complete Course

Course repository: https://github.com/ranadhir19/mlops-complete-course

This folder is the companion material for the Introduction video of
MLOps — The Complete Course (free), on The Architect's AI Workshop.
The Introduction is the first video in the learner path.

## Course overview

A model in production is not a model with a network cable. It is a
system: data arriving on someone else's schedule, code that changes,
traffic that spikes, a world that drifts away from the data the model
learned from. Systems like that are not admired into reliability.
They are engineered — designed, tested, deployed in small reversible
steps, monitored, and operated. That is the whole argument of this
course, and every lesson is an application of it.

Four principles carry the course:

1. Reproducibility is the foundation — if a model cannot be rebuilt
   from versioned code, data and parameters, then testing, audit and
   rollback are theatre.
2. Everything that can break is tested or monitored, and preferably
   both — data, code, model and infrastructure each get their own
   test surface and their own signals.
3. Deployments are experiments — a release is a hypothesis about
   production behaviour, rolled out gradually, measured, and
   reversible by design.
4. The lifecycle is one system — design, pipelines, serving,
   monitoring and retraining fail as a single loop, so we teach them
   as a single loop.

One system travels through the whole course: a demand-forecasting
service for a retailer that does not exist. It is a fictional
composite, built for teaching, and it is named as such every time it
matters. It starts as a served model with an evaluation report and
ends, in the final capstone, as a monitored, governed production
service operated through a scripted production month: injected
drift, a data outage, and a cost spike, all on purpose.

## Roadmap — 3 modules, 12 topics, 48 lessons, 3 capstones, 56 videos

Module 1, Foundations:

- MLO 1.01 ML system design and the lifecycle
- MLO 1.02 Data pipelines and feature stores
- MLO 1.03 Experiment tracking and the model registry
- MLO 1.04 CI/CD for ML — testing code, data and models

Module 2, Serving and deployment:

- MLO 2.01 Packaging and serving
- MLO 2.02 Model compression basics
- MLO 2.03 Deployment patterns, including the worked cloud example
  on Azure
- MLO 2.04 Cost and scaling

Module 3, Operations:

- MLO 3.01 Monitoring — drift, decay and data quality
- MLO 3.02 Retraining triggers and pipelines
- MLO 3.03 Governance — lineage, audit and approval gates
- MLO 3.04 Incident response for ML systems

Every topic arrives in four parts: a learning session, a whiteboard
session, a coding session with the real tool on screen, and a
tutorial that sets the exercise. Capstones: Capstone 1, From
notebook to a registered, reproducible model (after Module 1);
Capstone 2, Ship it safely (after Module 2); Capstone 3, Run it in
production (after Module 3, the course capstone).

## How the course is scored

This course is scored before it is published. A ten-dimension
benchmark, published in this repository, sets a bar of eighty-five
percent overall, with full marks required on accuracy, on practice
and assessment, and on transfer. Each module block is scored before
its first lesson publishes — misses included in the published record.

## The entry contract

Ready means all of the following, self-assessed honestly:

- Trained and validated a model with a held-out evaluation, and can
  explain what the evaluation does and does not prove.
- Served a model behind a small API and kept its evaluation report.
- Working Git, command line, reading logs, and writing and consuming
  a simple API.
- No formal mathematics prerequisite beyond the Machine Learning
  pathway; the statistics drawn on in the monitoring topics is
  referenced, not re-taught.

Not ready is not a rejection: it is a routing instruction to the
channel's Machine Learning pathway first.

## Start here

- Read the entry contract above and run the self-check in
  `entry_check/` (see `entry_check/README.md`).
- Do the Introduction exercise in `exercise.md` — a one-page audit
  of the served model you already own. Bring it to MLO 1.01.
