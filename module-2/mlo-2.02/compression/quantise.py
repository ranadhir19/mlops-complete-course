"""Int8 quantisation of the stored parameters (MLO 2.02 Part C).

The range is computed from the parameters themselves; the scale and
zero-point follow the Part B formulae. Parameters are stored as
eight-bit levels plus the scale and zero-point; at prediction time
the levels are dequantised and the model computes in ordinary
floating point. Any parameter clipped at the range ends is counted.
"""
import json
from pathlib import Path

TOPIC = Path(__file__).resolve().parent.parent


def quantise_value(value, low, high):
    scale = (high - low) / 255.0
    zero_point = round(-low / scale)
    level = round((value - low) / scale)
    clipped = level < 0 or level > 255
    level = min(255, max(0, level))
    return level, scale, zero_point, clipped


def dequantise_value(level, low, high):
    scale = (high - low) / 255.0
    return low + level * scale


def quantise_parameters(parameters):
    low, high = min(parameters), max(parameters)
    levels, clipped = [], 0
    for value in parameters:
        level, _scale, _zp, was_clipped = quantise_value(value, low, high)
        levels.append(level)
        clipped += 1 if was_clipped else 0
    scale = (high - low) / 255.0
    artefact = {"method": "int8-quantisation", "parent": {
        "model_name": "retailer-demand", "model_version": "1.0.0",
        "artefact_hash": "7a5e8e68a1d04386"},
        "range": [low, high], "scale": scale,
        "zero_point": round(-low / scale), "levels": levels,
        "clipped_count": clipped}
    return artefact


def dequantise_parameters(artefact):
    low, high = artefact["range"]
    return [dequantise_value(level, low, high) for level in artefact["levels"]]


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(TOPIC))
    from compression.model import ORIGINAL_PARAMETERS

    art = quantise_parameters(ORIGINAL_PARAMETERS)
    out = TOPIC / "compression" / "quantised.json"
    out.write_text(json.dumps(art, indent=2) + "\n")
    print(f"quantised artefact written: {out}")
    print(f"range {art['range']}, scale {art['scale']:.6f}, "
          f"zero-point {art['zero_point']}, clipped {art['clipped_count']}")
