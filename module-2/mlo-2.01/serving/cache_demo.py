"""Cache illustration, deliberately small and separate from the API.

A result cache keyed by the request fields plus the model version:
the version is in the key because an answer from a previous model is
not a cached answer, it is a wrong one. The freshness window printed
below is a design target the product agrees, not a measured result;
this demo shows the mechanism and its key discipline, and proves
nothing about performance at any real scale.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from serving.predict import load_bundle, predict  # noqa: E402

TOPIC = Path(__file__).resolve().parent.parent
FRESHNESS_WINDOW_SECONDS = 900  # design target, stated in the contract

_cache = {}


def cached_predict(bundle, record):
    key = (record["store"], record["family"], tuple(record["recent_units"]),
           record["promotion_uplift"], bundle["manifest"]["model_version"])
    if key in _cache:
        return _cache[key], True
    result = predict(bundle, record)
    _cache[key] = result
    return result, False


def main():
    bundle = load_bundle(TOPIC / "bundle")
    record = {"store": "S1", "family": "fresh",
              "recent_units": [149, 152, 152, 155], "promotion_uplift": 5}
    print(f"freshness window (design target): {FRESHNESS_WINDOW_SECONDS} seconds")
    first, hit1 = cached_predict(bundle, record)
    print(f"first request:  forecast={first['forecast']} from_cache={hit1}")
    second, hit2 = cached_predict(bundle, record)
    print(f"repeat request: forecast={second['forecast']} from_cache={hit2}")
    assert not hit1 and hit2 and first == second
    print("cache demo: the repeat was answered from the cache, keyed "
          "with the model version")
    return 0


if __name__ == "__main__":
    sys.exit(main())
