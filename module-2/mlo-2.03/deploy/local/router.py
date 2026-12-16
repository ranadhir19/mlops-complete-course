"""The local traffic-splitting router (the local reverse proxy's
routing rule, kept as plain code so the run is reproducible).

Routing is deterministic: at a candidate share of s percent, every
request whose index mod 100 falls below s goes to the candidate and
the rest to the champion, so a run's split can be replayed exactly.
When the rollback trigger fires, the router's candidate share is
rewritten to 0 and every later request goes to the champion.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from service import ServiceInstance  # noqa: E402
from trigger import RollbackTrigger  # noqa: E402


class Router:
    def __init__(self, champion, candidate, candidate_share_percent,
                 trigger):
        self.champion = champion
        self.candidate = candidate
        self.candidate_share_percent = candidate_share_percent
        self.trigger = trigger
        self.count = 0
        self.firing_record = None

    def route(self, record):
        index = self.count
        self.count += 1
        to_candidate = (self.candidate_share_percent > 0
                        and index % 100 < self.candidate_share_percent)
        if not to_candidate:
            return self.champion.handle(record)
        status, payload = self.candidate.handle(record)
        firing = self.trigger.observe(status >= 500)
        if firing is not None:
            self.firing_record = firing
            self.candidate_share_percent = 0
        return status, payload
