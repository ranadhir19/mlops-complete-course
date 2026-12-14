"""Topic harness for MLO 1.02: runs every test file and the
exercise pipeline smoke run. Exit 0 only if all pass.
Run: python3 validate.py"""
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
TESTS = ["tests/test_pipeline.py", "tests/test_transformations.py",
         "tests/test_point_in_time.py"]


def main():
    failed = []
    for rel in TESTS:
        print("== %s ==" % rel)
        r = subprocess.run([sys.executable, str(BASE / rel)],
                           capture_output=True, text=True)
        print(r.stdout, end="")
        if r.stderr:
            print(r.stderr, end="", file=sys.stderr)
        if r.returncode != 0:
            failed.append(rel)
    print("== exercises/mlo-1.02/pharmacy_pipeline.py (smoke) ==")
    r = subprocess.run([sys.executable,
                        str(BASE / "exercises/mlo-1.02/pharmacy_pipeline.py")],
                       capture_output=True, text=True)
    print(r.stdout, end="")
    if r.returncode != 0:
        failed.append("pharmacy_pipeline smoke")
    print("== reference_system/data/pipeline.py (clean fixture) ==")
    r = subprocess.run([sys.executable,
                        str(BASE / "reference_system/data/pipeline.py")],
                       capture_output=True, text=True)
    print(r.stdout, end="")
    if r.returncode != 0:
        failed.append("pipeline clean-fixture run")
    if failed:
        print("VALIDATE: FAIL ->", ", ".join(failed))
        return 1
    print("VALIDATE: PASS (all tests, exercise smoke, clean-fixture run)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
