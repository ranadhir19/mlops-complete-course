"""Lineage check for MLO 3.03: walks a sampled prediction
backwards through the seven links of the Whiteboard chain and
reports each break at its missing link."""
CHAIN = ["prediction", "serving_bundle", "model_artefact",
         "registry_entry", "evaluation_record", "training_run",
         "data_snapshot"]


def trace(prediction):
    """prediction: dict mapping link name to a record id or None."""
    for link in CHAIN:
        if not prediction.get(link):
            return {"traceable": False, "broken_at": link,
                    "links_present": [l for l in CHAIN if prediction.get(l)]}
    return {"traceable": True, "broken_at": None,
            "links_present": list(CHAIN)}


def trace_sample(predictions):
    results = [trace(p) for p in predictions]
    ok = sum(1 for r in results if r["traceable"])
    breaks = {}
    for r in results:
        if r["broken_at"]:
            breaks[r["broken_at"]] = breaks.get(r["broken_at"], 0) + 1
    return {"sample": len(predictions), "traceable": ok,
            "pct": round(100.0 * ok / len(predictions), 1) if predictions else 0.0,
            "breaks_by_link": breaks, "results": results}
