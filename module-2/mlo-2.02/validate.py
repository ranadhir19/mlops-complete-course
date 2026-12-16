#!/usr/bin/env python3
"""Validation harness for MLO 2.02: run the compression tests and
the measurement run (which regenerates quantised.json, pruned.json
and the worth-it REPORT.md from real measured numbers).
Working-directory independent; exits 0 only if every step passes.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main():
    steps = [
        ("compression tests", [sys.executable, str(ROOT / "tests/test_compression.py")]),
        ("measurement run", [sys.executable, str(ROOT / "compression/measure.py")]),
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
