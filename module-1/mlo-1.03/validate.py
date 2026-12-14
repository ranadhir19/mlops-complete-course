"""Validate the MLO 1.03 topic folder: compile all code, run all tests.

Run: python3 validate.py   (exit 0 = green, non-zero on any failure)
Standard library only.
"""
import os
import py_compile
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    failures = 0
    for name in ("tracking.py", "registry.py", "demo.py", "validate.py",
                 os.path.join("tests", "run_tests.py")):
        path = os.path.join(HERE, name)
        try:
            py_compile.compile(path, doraise=True)
            print("compile OK:", name)
        except py_compile.PyCompileError as exc:
            failures += 1
            print("compile FAIL:", name, exc)
    result = subprocess.run(
        [sys.executable, os.path.join(HERE, "tests", "run_tests.py")],
        capture_output=True, text=True)
    sys.stdout.write(result.stdout)
    sys.stderr.write(result.stderr)
    if result.returncode != 0:
        failures += 1
        print("tests FAIL: exit", result.returncode)
    # Exercise-data integrity: worked chain complete, offending chain has
    # exactly the one planted break at the data-snapshot link.
    sys.path.insert(0, HERE)
    import registry as registry_mod
    import tracking
    store = tracking.Store(os.path.join(HERE, "exercise_data", "mealkit"))
    reg = registry_mod.Registry(store)
    _c, broken_good = registry_mod.lineage_query(store, reg, "mealkit-demand", "v3")
    _c, broken_bad = registry_mod.lineage_query(store, reg, "mealkit-demand", "v4")
    if broken_good is None:
        print("exercise check OK: worked-example chain (v3) is complete")
    else:
        failures += 1
        print("exercise check FAIL: worked chain broken:", broken_good)
    if broken_bad and "data snapshot" in broken_bad:
        print("exercise check OK: offending chain (v4) breaks at the data link")
    else:
        failures += 1
        print("exercise check FAIL: offending break wrong:", broken_bad)
    if failures:
        print("VALIDATE: FAIL (%d)" % failures)
        return 1
    print("VALIDATE: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
