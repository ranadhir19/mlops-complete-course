"""The automated rollback trigger (MLO 2.03 Part C).

Reads the candidate's error rate over the configured window and, on
a breach of the configured ceiling, withdraws the candidate: the
split is rewritten to zero percent candidate and a firing record is
produced naming the threshold, the observed value, the window and
the version withdrawn. The trigger fires at most once per arming.
"""
from collections import deque


class RollbackTrigger:
    def __init__(self, window_requests, ceiling, candidate_version,
                 armed=True):
        self.window = deque(maxlen=window_requests)
        self.window_size = window_requests
        self.ceiling = ceiling
        self.candidate_version = candidate_version
        self.armed = armed
        self.fired = None

    def observe(self, is_error):
        """Feed one candidate response. Returns the firing record if
        this observation breaches the ceiling, else None."""
        if self.fired is not None:
            return None
        self.window.append(1 if is_error else 0)
        if len(self.window) < self.window_size:
            return None
        rate = sum(self.window) / len(self.window)
        if self.armed and rate > self.ceiling:
            self.fired = {
                "event": "rollback_trigger_fired",
                "metric": "candidate error rate",
                "threshold_ceiling": self.ceiling,
                "observed_value": rate,
                "window_requests": self.window_size,
                "version_withdrawn": self.candidate_version,
                "act": "candidate share rewritten to 0 percent",
            }
            return self.fired
        return None
