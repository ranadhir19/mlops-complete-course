"""The scaling-knee rule for MLO 2.04, stated before the test runs.

The knee is the first step where BOTH hold:
  - the step's p95 latency is at least 3 times the first step's
    p95 latency (the tail is rising steeply), and
  - the step's throughput gain over the previous step is under
    25 percent (completed requests have stopped keeping pace).
A table with no such step has no knee: the service was not pushed
past its knee inside the tested steps, and the record says so.
"""


def find_knee(steps):
    if len(steps) < 2:
        return None
    baseline_p95 = steps[0]["p95_ms"]
    for i in range(1, len(steps)):
        prev, step = steps[i - 1], steps[i]
        if prev["throughput_rps"] <= 0:
            continue
        gain = step["throughput_rps"] / prev["throughput_rps"] - 1.0
        if step["p95_ms"] >= 3.0 * baseline_p95 and gain < 0.25:
            return step
    return None
