"""Evaluation entry point (stub for MLO 1.01).

States the gate contract only: a candidate passes only when every
required check passes. Real gates are built in a later topic.
"""


def gate_decision(checks):
    """Return True only if checks is non-empty and every value is true."""
    return bool(checks) and all(checks.values())


if __name__ == "__main__":
    example = {"schema_ok": True, "slice_minimum_ok": True}
    print("example gate decision:", "PASS" if gate_decision(example) else "FAIL")
