#!/usr/bin/env python3
"""Validation harness for MLO 2.04: tests, the real load test
(writes results.json and knee.md), the autoscaling rule evaluation
and the budget alert exercise.
Working-directory independent; exits 0 only if every step passes.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main():
    steps = [
        ("scaling/budget tests", [sys.executable, str(ROOT / "tests/test_scaling_budget.py")]),
        ("load test", [sys.executable, str(ROOT / "loadtest/local/run_loadtest.py")]),
        ("scaling rules", [sys.executable, str(ROOT / "scaling/evaluate_rules.py")]),
        ("budget alerts", [sys.executable, str(ROOT / "budget/check_budget.py")]),
    ]
    failed = []
    for name, cmd in steps:
        print(f"== {name}: {' '.join(cmd)}")
        proc = subprocess.run(cmd, cwd=ROOT)
        print(f"== {name}: exit {proc.returncode}")
        if proc.returncode != 0:
            failed.append(name)
    if failed:
        print(f"VALIDATE: FAIL ({', '.join(failed)})")
        return 1
    print("VALIDATE: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
