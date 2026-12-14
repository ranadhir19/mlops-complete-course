"""Validation harness for the MLO 1.01 topic folder.

Runs the structure check on this folder and the full test suite.
Exits 0 only if both pass; exits non-zero on any failure.
Run:  python3 validate.py
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main():
    steps = [
        ("structure check", [sys.executable, str(ROOT / "structure_check.py"), str(ROOT)]),
        ("test suite", [sys.executable, str(ROOT / "tests/test_mlo_1_01.py")]),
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
