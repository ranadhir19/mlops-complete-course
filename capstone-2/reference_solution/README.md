# Capstone 2 reference solution

The worked solution to Capstone 2. Attempt the capstone from
`../brief.md` before reading this.

## The three starter failures, and their cures

1. **Contract fault.** The starter's `service.py` treats a missing
   `promotion_uplift` as no promotion and answers the request. The
   reference `service.py` refuses it: status 400, field
   `promotion_uplift` named — demonstrated in the run and pinned by
   a test. The starter's fault is also pinned by a test, so the
   exercise itself is verified: as shipped, the starter answers the
   malformed request with status 200.
2. **Compression trap.** The starter's `compression.py` quantises
   the output table to tens and judges on the overall error alone:
   overall MAE 2.5 against its stated 5.0 maximum — ADOPT. The
   reference report measures the slice the starter never computed:
   fresh-food MAE 5.0 against the stated 4.03 maximum, so the trap
   variant is REJECTED. The int8 parameter quantisation from
   MLO 2.02 is adopted on the full table: 21 payload bytes against
   the original's 40, overall MAE 2.75 and fresh-food MAE 3.5,
   unchanged.
3. **Disarmed rollback.** The starter's `canary.json` sets the
   trigger's `armed` flag to false: its monitor watches a breaching
   candidate for 40 straight errors and withdraws nothing. The
   reference `canary.py` arms the trigger; in the run, candidate
   1.1.0's injected fault drives its error rate to a measured 0.60
   over the 20-request window against the 0.10 ceiling, the trigger
   fires, the share returns to zero, and the 100 following requests
   are all answered by champion 1.0.0. The firing is written to
   `incident_record.json`.

## Load test and cost plan

Reused from the MLO 2.04 build, as the brief permits: the recorded
knee (concurrency 16 on the teaching host, knee throughput about
45.6 requests per second) sets the autoscaling lines in
`module-2/mlo-2.04/scaling/rules.json`, and the budget alert there
fires at 80 percent of the 350 dollar design-target budget against
the illustrative month of 309.90 dollars. Those figures are that
run's, on that machine, and the illustrative month is labelled
illustrative in both places.

## Run

```bash
python3 ../validate.py
```
