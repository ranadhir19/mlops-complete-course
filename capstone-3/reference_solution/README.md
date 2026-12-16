# Capstone 3 — Reference Solution

The reference operation of the scripted production month, in
`month_run.py`, run by `run_capstone.py`:

- **Monitoring** with thresholds stated in advance (drift ticket
  at TVD 0.10, freshness page at a 1-hour feed gap) detects the
  drift on its first day (TVD 0.15, PSI 0.115, computed from the
  month's shares) and pages on the day-18 outage — 5,400
  requests served on a stopped feed, 0.625 percent of the
  month's 720 hours.
- **Retraining executes**: the performance trigger fires on
  arrived labels against the recorded 3.16 / 4.03 lines, a
  challenger is trained on the post-drift rows, compared with
  the champion on the stated window, and the promote-or-reject
  decision is recorded — all four stages in `month_record.json`,
  satisfying the rubric's shown-execution rule.
- **Volume and cost**: 2,220,000 requests in the month; the
  illustrative cost is $309.90 + $60.64 = $370.54, computed from
  the MLO 2.04 illustrative figures and labelled illustrative.
- **Audit pack**: generated from the run's own records — 18 of
  20 required items present, with the two missing items named
  (label_delay_report, post_change_review).
- **Reviews**: one post-incident review per injected event in
  `reviews/`, each in the MLO 3.04 form with the gap the event
  exposed.

Run: `python3 ../validate.py` from the capstone folder, or
`python3 run_capstone.py` here after the tests.
