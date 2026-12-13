#!/usr/bin/env python3
"""Learner self-check for the MLOps course entry contract.

Verifies: Python version (3.10 or newer), Git present on PATH, and a
served-model project folder containing an evaluation report file.
Prints a plain pass-or-gap list and exits 0 when there are no gaps,
1 when any gap is found.

Usage: python3 entry_check.py [project_folder]
"""
import shutil, sys
from pathlib import Path

REPORT_NAMES = [
    "evaluation_report.md",
    "evaluation_report.txt",
    "evaluation_report.json",
    "evaluation.md",
    "report.md",
]
MIN_PYTHON = (3, 10)

def main(argv):
    results = []
    version = sys.version_info[:2]
    if version >= MIN_PYTHON:
        results.append(f"PASS: Python {version[0]}.{version[1]} is at or above {MIN_PYTHON[0]}.{MIN_PYTHON[1]}")
    else:
        results.append(f"GAP: Python {version[0]}.{version[1]} is below {MIN_PYTHON[0]}.{MIN_PYTHON[1]} — upgrade Python first")
    if shutil.which("git"):
        results.append("PASS: Git is present on PATH")
    else:
        results.append("GAP: Git was not found on PATH — install Git and run this check again")
    project = Path(argv[1]) if len(argv) > 1 else Path.cwd()
    if not project.is_dir():
        results.append(f"GAP: project folder does not exist: {project}")
    else:
        found = [name for name in REPORT_NAMES if (project / name).is_file()]
        if found:
            results.append(f"PASS: evaluation report found in the project folder: {found[0]}")
        else:
            results.append("GAP: no evaluation report file found in the project folder — expected one of: " + ", ".join(REPORT_NAMES))
    for line in results:
        print(line)
    gaps = [line for line in results if line.startswith("GAP")]
    print(f"Summary: {len(results) - len(gaps)} pass, {len(gaps)} gap(s)")
    return 1 if gaps else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv))
