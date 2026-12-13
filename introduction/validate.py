#!/usr/bin/env python3
"""Validate the Introduction companion material for MLOps — The Complete Course.
Checks: required files exist and are non-empty, Python artefacts compile,
the repository URL is correct, and no placeholder markers remain.
Exit 0 only when every check passes.
"""
import py_compile, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_URL = "https://github.com/ranadhir19/mlops-complete-course"
REQUIRED = ['README.md', 'exercise.md', 'entry_check/README.md', 'entry_check/entry_check.py']
PYTHON_FILES = ['entry_check/entry_check.py', 'validate.py']
PLACEHOLDERS = ["TODO", "TBD", "PLACEHOLDER", "Lorem ipsum", "XXX"]

def main():
    failures = []
    for rel in REQUIRED:
        p = ROOT / rel
        if not p.exists():
            failures.append(f"missing required file: {rel}")
        elif p.stat().st_size == 0:
            failures.append(f"required file is empty: {rel}")
    for rel in PYTHON_FILES:
        p = ROOT / rel
        if p.exists():
            try:
                py_compile.compile(str(p), doraise=True)
            except Exception as exc:
                failures.append(f"python file does not compile: {rel}: {exc}")
    readme = ROOT / "README.md"
    if readme.exists():
        text = readme.read_text(encoding="utf-8")
        if REPO_URL not in text:
            failures.append("README.md does not contain the correct repository URL")
        for marker in PLACEHOLDERS:
            if marker in text:
                failures.append(f"placeholder marker found in README.md: {marker}")
    for rel in REQUIRED:
        p = ROOT / rel
        if p.exists() and p.suffix == ".md":
            text = p.read_text(encoding="utf-8")
            for marker in PLACEHOLDERS:
                if marker in text:
                    failures.append(f"placeholder marker found in {rel}: {marker}")
    if failures:
        for f in failures:
            print("FAIL:", f)
        return 1
    print("Introduction companion material: all checks passed.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
