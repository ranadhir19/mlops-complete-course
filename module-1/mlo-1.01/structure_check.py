"""Structure check for the MLO 1.01 reference-system tree.

The tree is the design, so the design's two structural rules are
enforced here, not merely described:

1. every lifecycle stage has its folder, and the configuration and
   entry-check homes exist;
2. no raw data files sit under reference_system/data/ — references
   and schemas only.

Run:  python3 structure_check.py [root]
Exit code 0 means the tree passes; 1 means at least one violation,
with one FAIL line printed per violation.
Only the Python standard library is used.
"""
import sys
from pathlib import Path

REQUIRED_DIRS = (
    "reference_system/data",
    "reference_system/training",
    "reference_system/evaluation",
    "reference_system/registry",
    "reference_system/serving",
    "reference_system/monitoring",
    "reference_system/retraining",
    "config",
    "introduction/entry_check",
)
REQUIRED_FILES = (
    "config/design_budgets.json",
    "introduction/entry_check/entry_check.py",
    "reference_system/data/README.md",
)


def _allowed_in_data(path):
    if path.name == "README.md" or path.name == "references.json":
        return True
    if path.name.endswith(".schema.json"):
        return True
    return path.suffix.lower() == ".md"


def check_structure(root):
    root = Path(root)
    violations = []
    for rel in REQUIRED_DIRS:
        if not (root / rel).is_dir():
            violations.append(f"missing folder: {rel}")
    for rel in REQUIRED_FILES:
        if not (root / rel).is_file():
            violations.append(f"missing file: {rel}")
    data_dir = root / "reference_system" / "data"
    if data_dir.is_dir():
        for path in sorted(data_dir.rglob("*")):
            if path.is_file() and not _allowed_in_data(path):
                violations.append(f"raw data file under reference_system/data/: {path.relative_to(root)}")
    return violations


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    root = Path(argv[0]) if argv else Path(__file__).resolve().parent
    violations = check_structure(root)
    if violations:
        for violation in violations:
            print(f"FAIL {violation}")
        print(f"Structure check: FAIL ({len(violations)} violation(s))")
        return 1
    print("Structure check: PASS (all lifecycle folders present, no raw data under reference_system/data/)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
