"""Model card writer for MLO 3.03: renders the serving model's
card from its registry and evaluation records only, so the card
can never claim a figure the records do not hold."""


def render_card(registry, evaluation):
    lines = [
        f"# Model Card — {registry['model']} {registry['version']}",
        "",
        f"- Artefact hash (from registry record): {registry['artefact_hash']}",
        f"- Recorded overall MAE: {registry['recorded_overall_mae']}",
        f"- Recorded fresh-food slice MAE: {registry['recorded_fresh_food_mae']}",
    ]
    if evaluation and "window" in evaluation:
        lines.append(f"- Evaluation window: {evaluation['window']}")
    else:
        lines.append("- Evaluation window: not in the records — not claimed")
    return "\n".join(lines) + "\n"
