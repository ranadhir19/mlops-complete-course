"""Minimal feature store: a plain local JSON-lines file.

Every value is stored with BOTH timestamps from Part B:
  period_start / period_end -- the period the value describes
  available_at              -- when the value became knowable
Keeping available_at beside the value is what makes a point-in-time
join possible at all. Original teaching code, standard library only.
"""
import json
from datetime import date, datetime
from pathlib import Path


def _enc(v):
    if isinstance(v, (date, datetime)):
        return v.isoformat()
    return v


def write_value(path, feature_name, entity, value, period_start, period_end,
                available_at):
    entry = {
        "feature_name": feature_name,
        "entity": entity,
        "value": value,
        "period_start": _enc(period_start),
        "period_end": _enc(period_end),
        "available_at": _enc(available_at),
    }
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry) + "\n")
    return entry


def write_feature_set(path, features, entity, period_start, period_end,
                      available_at):
    return [write_value(path, name, entity, value, period_start, period_end,
                        available_at)
            for name, value in features.items()]


def read_all(path):
    p = Path(path)
    if not p.exists():
        return []
    out = []
    for line in p.read_text(encoding="utf-8").splitlines():
        if line.strip():
            e = json.loads(line)
            e["period_start"] = date.fromisoformat(e["period_start"])
            e["period_end"] = date.fromisoformat(e["period_end"])
            e["available_at"] = date.fromisoformat(e["available_at"])
            out.append(e)
    return out
