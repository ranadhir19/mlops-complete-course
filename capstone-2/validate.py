#!/usr/bin/env python3
"""Validation harness for Capstone 2: the reference solution's
tests (which also demonstrate the starter's three planted faults)
and the full reference run. Working-directory independent; exits 0
only if every step passes.
"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REFERENCE = HERE / "reference_solution"


def main():
    steps = [
        ("reference tests", [sys.executable, str(REFERENCE / "tests/test_capstone.py")]),
        ("reference run", [sys.executable, str(REFERENCE / "run_capstone.py")]),
    ]
    failed = []
    for name, cmd in steps:
        print(f"== {name}: {' '.join(cmd)}")
        proc = subprocess.run(cmd, cwd=REFERENCE)
        print(f"== {name}: exit {proc.returncode}")
        if proc.returncode != 0:
            failed.append(name)
    if failed:
        print(f"VALIDATE: FAIL ({', '.join(failed)})")
        return 1
    print("CAPSTONE 2 (starter present with three planted faults, "
          "reference solution verified): VALIDATE PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
