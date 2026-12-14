"""Training entry point (stub for MLO 1.01).

This topic designs the system's shape; it does not train a model.
The stub exists so the stage has real, runnable code in its home and
so the contract is executable: read the budgets from configuration,
name the data references that would be used, and stop. Later topics
replace the body without changing where it lives or what it reads.
"""
import json
from pathlib import Path


def load_budgets(config_path):
    return json.loads(Path(config_path).read_text(encoding="utf-8"))


def describe_run(config_path):
    budgets = load_budgets(config_path)
    return {
        "shape": budgets["serving"]["shape"],
        "cadence": budgets["run_schedule"]["cadence"],
        "fallback": budgets["availability"]["fallback"],
        "status": "stub: no model is trained in MLO 1.01",
    }


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2]
    print(json.dumps(describe_run(root / "config" / "design_budgets.json"), indent=2))
