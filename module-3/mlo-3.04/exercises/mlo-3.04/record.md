# The Provided Incident Record (from Part C's game-day run)

The runner's record, in full. All figures are the game-day's
own computed output on the fictional reference system.

- **Beats.** Injection 09:12; alert 09:47; decision 10:05;
  rollback 10:23; safe-mode check 10:23.
- **Monitoring output behind the alert.** Trailing 35-minute
  window fully post-shift: TVD 0.22 against the 0.20 design
  alert line; PSI 0.248, just under its 0.25 design line; window
  mean 32.0 to 44.4.
- **Decision record.** The duty holder rolled back on the TVD
  crossing plus the fresh-food concentration, noting the PSI
  line had not crossed and recording that disagreement.
- **Rollback record.** Traffic moved to retailer-demand 1.0.0;
  artefact hash 7a5e8e68a1d04386 verified against the registry.
- **Exposure counts.** 71 minutes at 20 requests per minute =
  1,420 requests; 355 fresh-food (25 percent share, a design
  setting); 2,130 excess units, estimated at 6 units per
  fresh-food request (a design setting — an estimate, not a
  measurement).
- **Safe-mode check.** The baseline path answered with its
  status declared on every response.
- **The session's gap note.** "Detection waited for the full
  monitoring window; a shorter window would have caught this
  sooner." One section of the record is thinner than a review
  would wish: the decision beat carries the duty holder's
  reasons but no record of who else was paged.
