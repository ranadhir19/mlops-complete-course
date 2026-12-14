"""Harness: generate fixtures if missing, run all tests, exit non-zero on failure."""
import os, subprocess, sys
BASE = os.path.dirname(os.path.abspath(__file__))

def main():
    if not os.path.exists(os.path.join(BASE, "data", "honest_snapshot.json")):
        r = subprocess.run([sys.executable, os.path.join(BASE, "data", "generate_snapshots.py")])
        if r.returncode != 0:
            return r.returncode
    failed = 0
    for t in ["tests/test_code.py", "tests/test_data.py", "tests/test_pipeline.py"]:
        print(f"=== {t} ===")
        r = subprocess.run([sys.executable, os.path.join(BASE, t)], cwd=BASE)
        if r.returncode != 0:
            failed += 1
    print("VALIDATE:", "PASS" if failed == 0 else f"FAIL ({failed} test files failed)")
    return 0 if failed == 0 else 1

if __name__ == "__main__":
    sys.exit(main())
