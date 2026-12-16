"""Champion-challenger promotion rule for MLO 3.02.

One evaluation window, fixed thresholds, slice minimums and a
stated improvement margin. The challenger must beat the champion
overall by at least the margin, beat it on the fresh-food slice
by at least the margin, and hold the slice under its maximum.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load_rule():
    return json.loads((HERE / "promote.json").read_text())


def mae(actuals, preds):
    return sum(abs(a - p) for a, p in zip(actuals, preds)) / len(actuals)


def evaluate(rows, rule=None):
    """rows: dicts with actual, champion, challenger, slice."""
    rule = rule or load_rule()
    margin = rule["improvement_margin"]
    champ = mae([r["actual"] for r in rows], [r["champion"] for r in rows])
    chall = mae([r["actual"] for r in rows], [r["challenger"] for r in rows])
    fresh = [r for r in rows if r["slice"] == "fresh-food"]
    champ_f = mae([r["actual"] for r in fresh], [r["champion"] for r in fresh])
    chall_f = mae([r["actual"] for r in fresh], [r["challenger"] for r in fresh])
    imp = (champ - chall) / champ if champ else 0.0
    imp_f = (champ_f - chall_f) / champ_f if champ_f else 0.0
    reasons = []
    if chall >= champ:
        reasons.append("challenger does not beat the champion overall")
    elif imp < margin:
        reasons.append(
            f"overall improvement {imp:.2%} is below the stated "
            f"margin {margin:.0%}: no proven improvement")
    if chall_f > rule["slice_maxima"]["fresh-food"]:
        reasons.append(
            f"fresh-food slice MAE {chall_f:.2f} exceeds its maximum "
            f"{rule['slice_maxima']['fresh-food']}")
    elif imp_f < margin:
        reasons.append(
            f"fresh-food improvement {imp_f:.2%} is below the stated "
            f"margin {margin:.0%}")
    return {
        "champion_overall_mae": round(champ, 4),
        "challenger_overall_mae": round(chall, 4),
        "overall_improvement_pct": round(imp * 100, 2),
        "champion_fresh_mae": round(champ_f, 4),
        "challenger_fresh_mae": round(chall_f, 4),
        "fresh_improvement_pct": round(imp_f * 100, 2),
        "decision": "REJECT" if reasons else "PROMOTE",
        "reasons": reasons,
    }
