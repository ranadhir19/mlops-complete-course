"""Two readers, one definition.

OfflineReader builds training examples by point-in-time join.
BatchScoringReader builds the feature row for the next decision.
Both read values materialised from definitions.compute_features --
neither re-implements a feature.

THE TIME RULE: for a decision at time T, a value may be used only
if available_at <= T. Among eligible values for a feature/entity,
the one with the latest available_at (then latest period_end) wins.
point_in_time_join(enforce_time_rule=False) exists ONLY so the
lesson and its test can show what the naive join leaks.
"""
from . import definitions, store as feature_store


def point_in_time_join(entries, entity, decision_time, enforce_time_rule=True):
    """Return {feature_name: value} knowable at decision_time."""
    chosen = {}
    for e in entries:
        if e["entity"] != entity:
            continue
        if enforce_time_rule and e["available_at"] > decision_time:
            continue  # the time rule: not knowable yet, so not usable
        key = e["feature_name"]
        rank = (e["available_at"], e["period_end"])
        if key not in chosen or rank > chosen[key][0]:
            chosen[key] = (rank, e["value"])
    return {k: v for k, (rank, v) in chosen.items()}


class OfflineReader:
    def __init__(self, store_path):
        self.entries = feature_store.read_all(store_path)

    def build_training_examples(self, entity, decision_times):
        return [{"entity": entity, "decision_time": t.isoformat(),
                 "features": point_in_time_join(self.entries, entity, t)}
                for t in decision_times]


class BatchScoringReader:
    def __init__(self, store_path):
        self.entries = feature_store.read_all(store_path)

    def build_next_row(self, entity, decision_time):
        return {"entity": entity, "decision_time": decision_time.isoformat(),
                "features": point_in_time_join(self.entries, entity, decision_time)}


def materialise(store_path, records, promotions, holidays, store_id, family,
                period_end, available_at):
    """Compute once (definitions) and store with both timestamps."""
    from datetime import timedelta
    features = definitions.compute_features(
        records, promotions, holidays, store_id, family, period_end,
        known_at=available_at)
    entity = store_id + "|" + family
    return feature_store.write_feature_set(
        store_path, features, entity,
        period_start=period_end - timedelta(days=27),
        period_end=period_end, available_at=available_at)
