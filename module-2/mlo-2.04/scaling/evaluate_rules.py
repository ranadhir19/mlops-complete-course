"""Evaluate the autoscaling rules against demand records.

A demand record is a list of per-minute request rates. The add rule
fires when the rate has stayed at or above its line (a stated share
of the recorded knee throughput) for its whole window; the remove
rule fires when the rate has stayed at or below its lower line for
its whole longer window. After either rule acts, the cool-down
suppresses both rules while the change takes effect — an autoscaler
that re-fires every minute is flapping, not scaling. Prints the
decisions for the demonstration records and writes them to
scaling/decisions.json.
"""
import json
import sys
from pathlib import Path

TOPIC = Path(__file__).resolve().parent.parent


def evaluate(rules, knee_rps, per_minute_rates):
    add = rules["add_rule"]
    remove = rules["remove_rule"]
    events = []
    replicas = 1
    cooldown_until = -1
    for minute, rate in enumerate(per_minute_rates):
        share = rate / knee_rps if knee_rps else 0.0
        if minute <= cooldown_until:
            continue
        if minute >= add["window_minutes"]:
            window = per_minute_rates[minute - add["window_minutes"]:minute]
            if all(r / knee_rps >= add["line"] for r in window):
                replicas += 1
                events.append({"minute": minute, "event": "add_replica",
                               "replicas": replicas,
                               "observed_share_of_knee": round(share, 3),
                               "line": add["line"]})
                cooldown_until = minute + rules["cooldown_minutes"]
                continue
        if minute >= remove["window_minutes"]:
            window = per_minute_rates[minute - remove["window_minutes"]:minute]
            if replicas > 1 and all(r / knee_rps <= remove["line"]
                                    for r in window):
                replicas -= 1
                events.append({"minute": minute, "event": "remove_replica",
                               "replicas": replicas,
                               "observed_share_of_knee": round(share, 3),
                               "line": remove["line"]})
                cooldown_until = minute + rules["cooldown_minutes"]
    return events


def main():
    rules = json.loads((TOPIC / "scaling" / "rules.json").read_text())
    results = json.loads((TOPIC / "loadtest" / "results.json").read_text())
    knee = results["knee"] or results["steps"][-1]
    knee_rps = knee["throughput_rps"]
    # Demonstration demand: quiet, then a sustained surge above the
    # add line, then a sustained fall below the remove line.
    rates = ([0.2 * knee_rps] * 10 + [0.85 * knee_rps] * 12
             + [0.1 * knee_rps] * 20)
    events = evaluate(rules, knee_rps, rates)
    for event in events:
        print(f"minute {event['minute']}: {event['event']} "
              f"(share of knee {event['observed_share_of_knee']}, "
              f"line {event['line']}) -> replicas {event['replicas']}")
    assert any(e["event"] == "add_replica" for e in events), \
        "add rule did not fire on a sustained surge"
    assert any(e["event"] == "remove_replica" for e in events), \
        "remove rule did not fire on a sustained fall"
    (TOPIC / "scaling" / "decisions.json").write_text(
        json.dumps({"knee_throughput_rps": knee_rps, "events": events},
                   indent=2) + "\n")
    print(f"scaling decisions written from knee throughput {knee_rps} req/s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
