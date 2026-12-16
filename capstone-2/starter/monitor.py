"""Capstone 2 starter canary monitor — NOT safe to ship.

Watches the candidate's error rate over the configured window. The
third planted failure lives in this machinery (see ../brief.md):
check what the monitor actually does when the ceiling is breached,
and what the configuration says about it.
"""
import json
from collections import deque
from pathlib import Path

HERE = Path(__file__).resolve().parent


class Monitor:
    def __init__(self, config):
        trigger = config["rollback_trigger"]
        self.window = deque(maxlen=trigger["window_requests"])
        self.ceiling = trigger["ceiling"]
        self.armed = trigger["armed"]
        self.candidate_share_percent = config["candidate_share_percent"]
        self.firing_record = None

    def observe(self, is_error):
        self.window.append(1 if is_error else 0)
        if len(self.window) < self.window.maxlen:
            return None
        rate = sum(self.window) / len(self.window)
        if rate > self.ceiling and self.armed:
            self.candidate_share_percent = 0
            self.firing_record = {
                "event": "rollback_trigger_fired",
                "observed_value": rate, "ceiling": self.ceiling}
            return self.firing_record
        return None


def load_monitor():
    config = json.loads((HERE / "canary.json").read_text())
    return Monitor(config)
