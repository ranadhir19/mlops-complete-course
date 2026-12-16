# The Provided Month (exercise data, fictional system)

Stated in the same fields the Part C dashboard uses. Recorded
baselines: overall MAE 2.75, fresh-food slice MAE 3.5. Drift
design lines: TVD ticket 0.10, page 0.20; PSI ticket 0.10,
page 0.25.

- **Week 1 — clean.** Quality green; TVD 0.03, PSI 0.02; labels
  current (24 h delay); real error 2.75 overall, 3.5 fresh-food.
- **Week 2 — data fault.** 12 percent of records duplicated and
  one feed stale by 30 hours; raw-window TVD 0.24, PSI 0.27;
  labels not yet arrived; quality panel red on duplicates and
  freshness.
- **Week 3 — open watch.** Quality green after the feed repair;
  TVD 0.15, PSI 0.115 persisting, concentrated in the fresh-food
  slice; labels still delayed (96 h); proxies disagree — drift
  says the world moved, the prediction distribution barely did.
- **Week 4 — confirmed decay.** Delayed labels arrived on clean
  data; real error 3.42 overall and 4.31 on the fresh-food slice,
  materially above both baselines; drift still present at
  TVD 0.15.
