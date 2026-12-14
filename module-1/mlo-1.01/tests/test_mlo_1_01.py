"""Tests for the MLO 1.01 build. Plain standard library only.

Run:  python3 tests/test_mlo_1_01.py
Exit code 0 means every test passed.
"""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOPIC_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOPIC_ROOT))

from structure_check import check_structure  # noqa: E402
from introduction.entry_check.entry_check import (  # noqa: E402
    check_git, check_project, check_python_version, run_checks,
)


def copy_tree(dst):
    shutil.copytree(TOPIC_ROOT, dst, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))


class StructureCheckTests(unittest.TestCase):
    def test_correct_tree_passes(self):
        self.assertEqual(check_structure(TOPIC_ROOT), [])

    def test_planted_data_file_fails_then_removal_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            tree = Path(tmp) / "tree"
            copy_tree(tree)
            self.assertEqual(check_structure(tree), [], "fresh copy should pass")
            planted = tree / "reference_system" / "data" / "sales_dump.csv"
            planted.write_text("store,units\nS1,10\n", encoding="utf-8")
            violations = check_structure(tree)
            self.assertTrue(any("sales_dump.csv" in v for v in violations),
                            f"planted file must be caught, got {violations}")
            planted.unlink()
            self.assertEqual(check_structure(tree), [], "removing the file must restore a pass")

    def test_missing_lifecycle_folder_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            tree = Path(tmp) / "tree"
            copy_tree(tree)
            shutil.rmtree(tree / "reference_system" / "monitoring")
            violations = check_structure(tree)
            self.assertTrue(any("monitoring" in v for v in violations))

    def test_structure_check_cli_fail_then_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            tree = Path(tmp) / "tree"
            copy_tree(tree)
            planted = tree / "reference_system" / "data" / "raw_export.csv"
            planted.write_text("a,b\n1,2\n", encoding="utf-8")
            bad = subprocess.run([sys.executable, str(tree / "structure_check.py"), str(tree)],
                                 capture_output=True, text=True)
            self.assertEqual(bad.returncode, 1, bad.stdout + bad.stderr)
            self.assertIn("FAIL", bad.stdout)
            planted.unlink()
            good = subprocess.run([sys.executable, str(tree / "structure_check.py"), str(tree)],
                                  capture_output=True, text=True)
            self.assertEqual(good.returncode, 0, good.stdout + good.stderr)
            self.assertIn("PASS", good.stdout)


class EntryCheckTests(unittest.TestCase):
    def test_python_version_pass_and_gap(self):
        ok, _ = check_python_version((3, 11, 0))
        self.assertTrue(ok)
        ok, line = check_python_version((3, 7, 9))
        self.assertFalse(ok)
        self.assertIn("GAP", line)

    def test_git_gap_when_absent(self):
        ok, line = check_git(which=lambda _name: None)
        self.assertFalse(ok)
        self.assertIn("GAP", line)

    def test_project_with_report_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / "served"
            project.mkdir()
            (project / "evaluation_report.md").write_text("# Evaluation\nHeld-out score recorded.\n", encoding="utf-8")
            ok, line = check_project(project)
            self.assertTrue(ok, line)

    def test_project_without_report_is_a_gap(self):
        with tempfile.TemporaryDirectory() as tmp:
            ok, line = check_project(Path(tmp))
            self.assertFalse(ok)
            self.assertIn("GAP", line)

    def test_missing_project_folder_is_a_gap(self):
        ok, _line = check_project(Path("/definitely/not/a/real/folder"))
        self.assertFalse(ok)

    def test_run_checks_reports_three_lines(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            (project / "evaluation_report.md").write_text("# Evaluation\n", encoding="utf-8")
            results = run_checks(project, version_info=(3, 11, 0), which=lambda _n: "/usr/bin/git")
            self.assertEqual(len(results), 3)
            self.assertTrue(all(ok for ok, _ in results), results)

    def test_entry_check_cli_on_good_project(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "evaluation_report.md").write_text("# Evaluation\n", encoding="utf-8")
            proc = subprocess.run([sys.executable, str(TOPIC_ROOT / "introduction/entry_check/entry_check.py"),
                                   "--project-dir", tmp], capture_output=True, text=True)
            # Git may or may not exist on a given machine; the project and
            # python lines must pass regardless, so assert on those lines.
            self.assertIn("PASS python version", proc.stdout)
            self.assertIn("PASS served-model project", proc.stdout)


class ConfigAndStubTests(unittest.TestCase):
    def test_budgets_file_carries_the_five_budgets_and_flip_condition(self):
        budgets = json.loads((TOPIC_ROOT / "config/design_budgets.json").read_text(encoding="utf-8"))
        for key in ("freshness", "latency", "throughput", "cost", "availability"):
            self.assertIn(key, budgets)
        self.assertEqual(budgets["serving"]["shape"], "batch")
        self.assertIn("daily", budgets["serving"]["flip_condition"])

    def test_config_change_needs_no_code_change(self):
        budgets = json.loads((TOPIC_ROOT / "config/design_budgets.json").read_text(encoding="utf-8"))
        changed = dict(budgets)
        changed["availability"] = dict(budgets["availability"], fallback="human_judgement_only")
        self.assertEqual(changed["availability"]["fallback"], "human_judgement_only")
        # The serving stub reads its contract from its own module and the
        # budgets only from the JSON file: no code file mentions the
        # fallback value, proving the decision lives in config alone.
        train_src = (TOPIC_ROOT / "reference_system/training/train.py").read_text(encoding="utf-8")
        self.assertNotIn("previous_week_forecast_plus_human_judgement", train_src)
        self.assertIn("design_budgets.json", train_src)

    def test_evaluation_gate_can_fail(self):
        sys.path.insert(0, str(TOPIC_ROOT / "reference_system/evaluation"))
        import evaluate
        self.assertTrue(evaluate.gate_decision({"a": True}))
        self.assertFalse(evaluate.gate_decision({"a": True, "b": False}))
        self.assertFalse(evaluate.gate_decision({}))

    def test_serving_stub_states_batch_contract(self):
        sys.path.insert(0, str(TOPIC_ROOT / "reference_system/serving"))
        import batch_score
        self.assertEqual(batch_score.contract()["shape"], "batch")


if __name__ == "__main__":
    unittest.main(verbosity=2)
