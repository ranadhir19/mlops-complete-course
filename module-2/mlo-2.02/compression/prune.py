"""Magnitude pruning at a stated threshold (MLO 2.02 Part C).

Parameters whose absolute value is below PRUNE_THRESHOLD are set to
exactly zero and recorded as removed. The pruned artefact is stored
in a sparse form — only the surviving values and their positions —
so its file size is a real, comparable number rather than a dense
file full of zeros. The predict path does not skip zero weights, and
no latency saving is claimed for pruning in this build.
"""
import json
from pathlib import Path

TOPIC = Path(__file__).resolve().parent.parent
PRUNE_THRESHOLD = 0.3


def prune_parameters(parameters, threshold=PRUNE_THRESHOLD):
    surviving = [(i, v) for i, v in enumerate(parameters)
                 if abs(v) >= threshold]
    removed = len(parameters) - len(surviving)
    artefact = {"method": "magnitude-pruning", "parent": {
        "model_name": "retailer-demand", "model_version": "1.0.0",
        "artefact_hash": "7a5e8e68a1d04386"},
        "threshold": threshold, "removed_count": removed,
        "sparse": {"positions": [i for i, _ in surviving],
                   "values": [v for _, v in surviving]},
        "parameter_count": len(parameters)}
    return artefact


def expand_parameters(artefact):
    params = [0.0] * artefact["parameter_count"]
    for pos, value in zip(artefact["sparse"]["positions"],
                          artefact["sparse"]["values"]):
        params[pos] = value
    return params


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(TOPIC))
    from compression.model import ORIGINAL_PARAMETERS

    art = prune_parameters(ORIGINAL_PARAMETERS)
    out = TOPIC / "compression" / "pruned.json"
    out.write_text(json.dumps(art, indent=2) + "\n")
    print(f"pruned artefact written: {out}")
    print(f"threshold {art['threshold']}, removed {art['removed_count']} "
          f"of {art['parameter_count']} parameters")
