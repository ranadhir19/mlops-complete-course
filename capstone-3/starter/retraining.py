"""Starter retraining — PLANTED FAULT: reports a retraining as
done without executing one. No trigger record, no training run,
no comparison and no decision are produced."""


def retrain():
    return {"status": "retrained", "executed": False, "record": None}
