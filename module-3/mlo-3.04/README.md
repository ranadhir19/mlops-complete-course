# MLO 3.04 — Incident Response for ML Systems

Runnable build for MLO 3.04 Part C: a game-day against the
reference service, run with the course's own tooling.

- `incident/game_day.json` — the incident configuration, all
  design settings stated before the injection: the shifted mix
  (the Whiteboard's incident shares), 20 requests per minute,
  a 35-minute monitoring window, the TVD 0.20 / PSI 0.25 alert
  lines, and the two pre-registered budgets (detection within
  45 minutes; exposure within 1,600 requests).
- `incident/injector.py` — replays the shifted stream; its start
  is written to the incident record by the runner and never
  announced to the detection path.
- `incident/game_day.py` — the runner owns the clock and the
  record. Detection fires only when the trailing window is fully
  post-shift and its TVD crosses the line, so the lag is
  computed, not scripted: injection 09:12, alert 09:47
  (35 minutes), decision 10:05, rollback 10:23 — 71 minutes of
  exposure, 1,420 requests, 355 of them fresh-food, an estimated
  2,130 excess units. At detection the drift reads TVD 0.22,
  PSI 0.248, mean 32.0 to 44.4, computed from the injected mix.
- The rollback runs through the registry: traffic returns to
  retailer-demand 1.0.0, its artefact hash verified against the
  registry record, and the move is written to the MLO 3.03 audit
  trail.
- `incident/safe_mode.py` — serves the seasonal baseline with
  its status declared in every response, checked during the run.
- A record that breaches a pre-registered budget is scored a
  failure in the record itself; a record with an untimestamped
  beat refuses to close.

Run: `python3 validate.py` (tests plus the game-day, which
writes `incident_record.json` — the provided record for the
Part D exercise).

## Mapping to the planning document's section 2 principles

- **Reproducibility is the foundation.** The incident is a
  configuration file and a runner; anyone can replay it and get
  the same record.
- **Everything that can break is tested or monitored.** The
  game-day tests the monitoring, the rollback and the safe-mode
  path together, on purpose, before production does it by
  accident.
- **Deployments are experiments.** Rollback is a designed,
  rehearsed path with its hash verified — not an improvisation.
- **The lifecycle is one system.** Detection, decision, rollback
  and audit are one record because in production they are one
  event.
