# MLO 2.02 Exercise — Compression Plan Under Constraints

Part D (Tutorial) exercise for MLO 2.02, Model Compression.
Everything here is fictional and invented for teaching. The full
briefs also live in `exercises/mlo-2.02/briefs.md`, the template in
`exercises/mlo-2.02/template.md`, and the reference plans — to be
opened only after your own attempt — in
`exercises/mlo-2.02/reference_plans_sealed/REFERENCE_PLANS.md`.

## The briefs

### Brief 1 — Solmira Field Systems (offline handheld scanner)

Solmira is a fictional solar inspection firm. Its defect-spotting
model must live on an offline handheld scanner. The brief's
figures: the scanner has 12 MB of storage reserved for the model
and the model as shipped needs 19 MB; a reading must be answered
within 300 milliseconds on the scanner's processor or the inspector
stops using it; the model is never updated in the field, so what
ships is what runs for a year; the slice that carries the product
is cracked panels, 6 in every 100 inspections.

### Brief 2 — Pemberwick (library kiosks)

Pemberwick is a fictional library service. Its recommendation model
runs on kiosk hardware that cannot be replaced this year. The
brief's figures: the model as shipped uses 480 MB of the kiosks'
512 MB memory limit, inside an 800 millisecond latency budget it
currently meets; a planned content update, already scheduled, grows
the model by about 25 percent, which would put it over the memory
limit; the kiosks are replaced next year, when the constraint
disappears.

### Brief 3 — Arcline Inspection (welding workstation)

Arcline is a fictional welding inspection firm. Its model runs on a
workstation in the inspection office. The brief's figures: the
workstation has storage and time in ample supply — the model uses
under 2 percent of either; the product's whole value is its rarest
defect class, hairline cracks, 3 in every 1,000 welds, where a
missed crack can mean a failed structure; no customer has ever
asked for the model to be smaller, faster, or cheaper.

## Your task

For each brief, write a compression plan with four sections:

1. **Binding constraint** — named from the brief's own figures, or
   the plain statement that none binds, with the cost of doing
   nothing stated.
2. **Method and settings** — the compression method that addresses
   that constraint, or no compression where that is the right
   answer, with settings proposed in advance and reasons.
3. **Predicted costs** — numbers with derivations, labelled as
   predictions: size, accuracy overall and on the brief's named
   slice, and latency.
4. **Measurement gate** — the evaluation set, the slices, the
   acceptance line, the rejection line, and the lineage the
   compressed bundle's manifest must record.

## Rubric (100 points, published with the exercise)

- The binding constraint identified from the brief's own figures,
  with the cost of doing nothing stated: 25.
- The method chosen to address that constraint — including no
  compression, where that is the right answer — with settings and
  reasons: 25. A plan that compresses the brief whose figures bind
  no constraint caps this section at half marks.
- Predicted costs stated as numbers with derivations, labelled as
  predictions, covering size, accuracy overall and on the named
  slice, and latency: 25. A predicted figure presented as a
  measurement caps this section at half marks.
- The measurement gate complete — evaluation set, slices,
  acceptance and rejection lines, and the lineage the compressed
  bundle must record: 25.

**Pass mark: 70/100.**

## Redo routing

A section scoring below 18 is redone alone:

- Weak constraints: return to the briefs and Part A.
- Weak method choices: return to Part A's three methods and
  Part C's two builds.
- Weak predictions: return to Part B's arithmetic and Part A's
  measurement discipline.
- Weak gates: return to MLO 1.04's evaluation gate and Part C's
  decision rule.

If the total is still below 70 after one redo, repeat the MLO 2.02
tutorial in full before attempting MLO 2.03.
