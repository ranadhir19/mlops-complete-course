# Reference Calls — SEALED (open only after your own attempt)

- **Week 1 — all clear, no incident.** Evidence: quality green,
  TVD 0.03 / PSI 0.02 below every line, error at the baselines.
  Action: none; model owner notes the week in the duty log.
- **Week 2 — incident, data incident (not a model incident).**
  Evidence: duplicates and a stale feed on the quality panel;
  the raw-window drift spike (proxy) is computed on corrupted
  data and proves nothing about the model. Action: data owner
  quarantines the batch and repairs the feed; no retraining is
  ordered. Escalation: if drift persists on clean data, re-call.
- **Week 3 — open watch (neither pageable incident nor all
  clear).** Evidence: quality green, TVD 0.15 / PSI 0.115
  (proxies) concentrated in fresh-food, labels delayed, proxies
  disagreeing. Action: model owner raises a ticket, shortens the
  label-delay watch, and names the escalation condition —
  arrived labels above the 3.16 / 4.03 lines convert the watch
  to a model incident.
- **Week 4 — incident, model incident (confirmed decay).**
  Evidence: labels arrived on clean data; error 3.42 overall and
  4.31 fresh-food, above both baselines and above the trigger
  lines. Action: model owner fires the MLO 3.02 retraining
  trigger with this record as its evidence.
- **Month as a whole.** Week 2's risk was imitated (a data fault
  wearing a drift costume); week 4's was real. One concrete
  change: compute drift only on quality-passed windows, so a
  corrupted window can never again present as drift.
