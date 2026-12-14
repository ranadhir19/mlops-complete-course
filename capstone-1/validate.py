import subprocess, sys, os
r = subprocess.run([sys.executable, "tests/test_capstone.py"], cwd="reference_solution")
if r.returncode != 0:
    raise SystemExit("reference tests failed")
r = subprocess.run([sys.executable, "run_capstone.py"], cwd="reference_solution")
if r.returncode != 0:
    raise SystemExit("reference run failed")
print("CAPSTONE 1 (starter present, reference solution verified): VALIDATE PASS")
