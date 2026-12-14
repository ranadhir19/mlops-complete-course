import subprocess, sys
r = subprocess.run([sys.executable, "run_capstone.py"])
if r.returncode != 0:
    raise SystemExit("run_capstone failed")
r = subprocess.run([sys.executable, "tests/test_capstone.py"])
if r.returncode != 0:
    raise SystemExit("tests failed")
print("CAPSTONE 1 REFERENCE SOLUTION: VALIDATE PASS")
