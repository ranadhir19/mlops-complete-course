# Reference audit — SEALED: open only after your own attempt

The three silent doors in `../pharmacy_pipeline.py`:

1. **Boundary (30).** `ingest` checks only that keys exist. A record
   with quantity -50, or a product code the pharmacy has never
   stocked, passes through untouched. Demonstrating input:
   `{"product": "seasonal syrup", "day": <a date>, "quantity": -50,
   "unit": "units"}` is accepted and then lowers the demand total.
   Downstream harm: understated demand, under-ordering two days
   later, empty shelves for a seasonal line. Closing check, placed
   in `ingest` at the boundary: reject records whose quantity is
   negative or whose product is outside the stocked list, with a
   reason recorded per record.
2. **Transformation (30).** `seven_day_demand` adds `quantity`
   without reading `unit`. One branch reports in cases of twelve,
   the rest in units, so 2 cases enter the total as 2 instead of
   24. Demonstrating input: a record with quantity 2 and unit
   "cases" inside the window raises the total by 2, not 24.
   Downstream harm: demand understated twelve-fold on case-reported
   days, so orders are too small exactly when a branch reports that
   way. Closing check, placed in the transformation (the earliest
   point that protects every consumer): convert cases to units
   (multiply by 12) before summing, and test both units.
3. **Time (30).** `demand_feature_for_order` flags a promotion on
   the delivery day by date alone and never looks at
   `available_at`. A promotion first planned after the order was
   placed still sets the flag, so the feature claims knowledge the
   ordering decision could not have had. Demonstrating input: a
   promotion on the delivery day with `available_at` three days
   after `order_day` sets the flag to True. Downstream harm:
   offline evaluation looks better than the live system can ever
   be, and order quantities are tuned to promotions nobody knew
   about in time. Closing check, placed in the join (not the
   model): require `available_at` on or before `order_day`.

Audit discipline (10): findings stated as demonstrations with the
inputs above (or equivalents), fixes at the earliest protective
point, and the rounding weakness in the log line NOT reported as a
data door — it is the tutorial's worked example of a harmless flaw.
