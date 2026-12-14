"""Learner entry check for MLOps — The Complete Course.

Built for MLO 1.01 from the specification first stated in the course
Introduction. It checks three things about the machine it runs on
and prints a plain pass-or-gap list:

1. the local Python version is new enough for the course,
2. Git is available on the path,
3. a served-model project folder exists and contains an evaluation
   report file.

A gap is a routing instruction, not a failure of the learner: each
gap line says what to fix or which earlier material to revisit.
Only the Python standard library is used.
"""
import argparse
import shutil
import sys
from pathlib import Path

MINIMUM_PYTHON = (3, 9)
REPORT_NAMES = ("evaluation_report.md", "evaluation_report.txt",
                "evaluation_report.json", "eval_report.md",
                "evaluation.md")


def check_python_version(version_info=None):
    version = tuple((version_info or sys.version_info)[:3])
    ok = version[:2] >= MINIMUM_PYTHON
    label = ".".join(str(part) for part in version)
    if ok:
        return True, f"PASS python version {label} (minimum {MINIMUM_PYTHON[0]}.{MINIMUM_PYTHON[1]})"
    return False, f"GAP  python version {label} is below {MINIMUM_PYTHON[0]}.{MINIMUM_PYTHON[1]} — install a newer Python and run this check again"


def check_git(which=None):
    found = (which or shutil.which)("git")
    if found:
        return True, f"PASS git found at {found}"
    return False, "GAP  git not found on the path — install Git, then revisit the Introduction entry contract"


def find_evaluation_report(project_dir):
    project = Path(project_dir)
    if not project.is_dir():
        return None
    for name in REPORT_NAMES:
        candidate = project / name
        if candidate.is_file():
            return candidate
    for path in sorted(project.iterdir()):
        if path.is_file() and "evaluation" in path.name.lower() and path.suffix.lower() in {".md", ".txt", ".json"}:
            return path
    return None


def check_project(project_dir):
    project = Path(project_dir)
    if not project.is_dir():
        return False, f"GAP  served-model project folder not found: {project} — build the Machine Learning pathway final project first, then run this check against its folder"
    report = find_evaluation_report(project)
    if report is None:
        return False, f"GAP  no evaluation report file in {project} — add an evaluation report (one of: {', '.join(REPORT_NAMES)}), then run this check again"
    return True, f"PASS served-model project found at {project} with evaluation report {report.name}"


def run_checks(project_dir, version_info=None, which=None):
    return [
        check_python_version(version_info),
        check_git(which),
        check_project(project_dir),
    ]


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check that a learner machine and project meet the course entry contract.")
    parser.add_argument("--project-dir", default=".", help="Folder of the served-model project to check (default: current folder)")
    args = parser.parse_args(argv)
    results = run_checks(args.project_dir)
    for _ok, line in results:
        print(line)
    gaps = sum(1 for ok, _line in results if not ok)
    print(f"Result: {len(results) - gaps} pass, {gaps} gap(s)")
    return 0 if gaps == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
