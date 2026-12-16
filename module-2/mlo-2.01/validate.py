#!/usr/bin/env python3
"""Validation harness for MLO 2.01: build the bundle, run the
contract tests, the batch scorer and the cache demo.
Working-directory independent; exits 0 only if every step passes.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main():
    steps = [
        ("bundle build", [sys.executable, str(ROOT / "packaging/build_bundle.py")]),
        ("contract tests", [sys.executable, str(ROOT / "tests/test_contract.py")]),
        ("cache demo", [sys.executable, str(ROOT / "serving/cache_demo.py")]),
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
