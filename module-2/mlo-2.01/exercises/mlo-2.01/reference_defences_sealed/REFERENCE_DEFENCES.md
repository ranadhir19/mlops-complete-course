# MLO 2.01 reference defences (sealed — attempt the exercise first)

- **PedalPost — online.** The promise is born at checkout, inside a
  2-second budget, from a network state that changes minute by
  minute and is worthless after 5 minutes (4 in 100 refunds).
  Only an online serving answers a question that does not exist
  until the customer asks it, from state that must be current.
  Flip condition: if promises were ever computed ahead of checkout
  from a stable schedule, batch would do. Batch fails the freshness
  figure; streaming maintains a running answer nobody reads between
  checkouts, at the highest running cost.
- **Fernbrook — batch.** The decision rhythm is weekly: data is
  complete Sunday 18:00 and the plan is due Monday 06:00, a
  12-hour window in which a 10-minute and a 10-hour computation are
  worth the same. Batch scores every store in one run inside that
  window. Flip condition: if stocking decisions moved inside the
  week, the shape would be revisited. Online buys latency the
  rhythm cannot use; streaming maintains answers for a question
  asked once a week.
- **Harbourline — streaming.** The question is always the same —
  what is true at this stop right now — and its inputs change every
  15 seconds while its readers refresh every 30 seconds and
  forbid answers older than 1 minute. A maintained, continuously
  updated estimate is the shape that fits; batch cannot meet the
  1-minute freshness line, and per-request online scoring
  recomputes from scratch what a stream maintains once. Flip
  condition: if boards refreshed on a minutes-long cycle from
  slowly changing inputs, online would suffice.

Each defence uses only figures stated in its brief.
