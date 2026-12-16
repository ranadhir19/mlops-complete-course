# MLO 2.04 Exercise — Scaling and Cost Plan From a Forecast

Part D (Tutorial) exercise for MLO 2.04, Scaling and Cost.
Everything here is fictional and invented for teaching. The full
briefs also live in `exercises/mlo-2.04/briefs.md`, the template in
`exercises/mlo-2.04/template.md`, and the reference plans — to be
opened only after your own attempt — in
`exercises/mlo-2.04/reference_plans_sealed/REFERENCE_PLANS.md`.

## The briefs

### Brief 1 — Halcyon Ferries (sailing-demand model)

Halcyon Ferries is a fictional passenger ferry operator. Its
sailing-demand model is asked about throughout the day. The brief's
figures: weekday traffic is the baseline; weekend traffic runs at
four times the weekday baseline; a holiday peak is forecast at nine
times the baseline for ten days a year; requests tolerate a short
wait — a few seconds costs nothing the operator measures — but a
failed request is a lost booking enquiry.

### Brief 2 — Tamarack Field Notes (product-guidance service)

Tamarack Field Notes is a fictional outdoor-equipment retailer's
product-guidance service. The brief's figures: traffic is smooth,
with no sharp peaks at any hour; it grows at 6 percent a month,
every month, for the year ahead; the retailer states a preference
for a predictable bill over a variable one, and will pay a modest
premium for predictability.

### Brief 3 — Corvid Lane Radiology (triage-support model)

Corvid Lane Radiology is a fictional imaging clinic group. Its
triage-support model runs at low volume, in clinic hours only —
07:00 to 19:00, six days a week. The brief's figures: a strict
latency line of 500 milliseconds, set by the clinic workflow; an
unavailable service closes clinics, because triage stops without
it; overnight and on the closed day, the service serves nobody at
all.

## Your task

For each brief, write a scaling and cost plan with four sections:

1. **Forecast read as a shape** — baseline, peak, duration and
   growth, taken from the brief.
2. **Capacity design** — the always-on floor, scaling steps and
   autoscaling rules, knee establishment by test, and headroom
   above the forecast peak, with figures labelled as design
   settings or targets.
3. **Cost plan** — the month priced line by line, budget and
   alerts with owners, and the peak period priced separately.
4. **The cheaper design rejected** — a genuinely cheaper design,
   priced the same way, refused for brief-grounded reasons with
   the consequence stated. For at least one brief, record honestly
   where the cheaper design is right for part of the day or year.

## Rubric (100 points, published with the exercise)

- The forecast read as a shape, with baseline, peak, duration and
  growth taken from the brief: 25.
- The capacity design complete — floor, scaling steps and rules,
  knee establishment by test, headroom stated, figures labelled as
  design settings or targets: 25. A plan that gives all three
  briefs the same capacity shape caps this section at half marks.
- The cost plan complete — the month priced line by line, budget
  and alerts with owners, peak period priced separately: 25.
- The cheaper design rejected fairly — genuinely cheaper, priced
  the same way, refused for brief-grounded reasons with the
  consequence stated: 25. A rejected design priced differently from
  the accepted plan, or refused without a stated consequence, caps
  this section at half marks.

**Pass mark: 70/100.**

## Redo routing

A section scoring below 18 is redone alone:

- Weak forecast reading: return to the tutorial's method.
- Weak capacity design: return to Part C's load test and knee.
- Weak cost plans: return to the Whiteboard's decomposition.
- Weak rejections: return to Part A's account of what each lever
  buys.

If the total is still below 70 after one redo, repeat the MLO 2.04
tutorial in full before attempting Capstone 2.
