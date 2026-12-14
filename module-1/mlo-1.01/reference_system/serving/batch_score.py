"""Batch scoring entry point (stub for MLO 1.01).

Contract, stated here until the serving module builds it properly:
- Input: the data references named in reference_system/data/references.json.
- Output: one forecast per store and product family for the next
  week, written as a table the ordering tool reads, with the fallback
  flag set whenever the fallback forecast is used instead.
- Shape: one scheduled batch run. There is no per-request endpoint
  in this design, and adding one reopens the design under the flip
  condition recorded in config/design_budgets.json.
"""

CONTRACT = {
    "shape": "batch",
    "input": "data references, never raw files committed to this repo",
    "output": "next-week forecast per store and product family, fallback flag included",
}


def contract():
    return dict(CONTRACT)


if __name__ == "__main__":
    for key, value in contract().items():
        print(f"{key}: {value}")
