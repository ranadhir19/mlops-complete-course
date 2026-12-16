#!/usr/bin/env python3
"""Validation harness for MLO 3.01: run the monitoring tests and
the end-to-end monitoring run. Working-directory independent;
exits 0 only if every step passes."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main():
    steps = [
        ("monitoring tests", [sys.executable, str(ROOT / "tests/test_monitoring.py")]),
        ("monitoring run", [sys.executable, str(ROOT / "run_monitoring.py")]),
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
