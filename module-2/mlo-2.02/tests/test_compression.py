"""Tests for MLO 2.02 compression: round trips, bounds, manifests."""
import sys
import unittest
from pathlib import Path

TOPIC = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TOPIC))

from compression import prune, quantise  # noqa: E402
from compression.model import ORIGINAL_PARAMETERS, evaluate  # noqa: E402


class CompressionTests(unittest.TestCase):
    def test_board_hand_example_exact(self):
        level, scale, zero_point, clipped = quantise.quantise_value(
            0.437, -1.28, 1.27)
        self.assertEqual((level, round(scale, 6), zero_point, clipped),
                         (172, 0.01, 128, False))
        self.assertAlmostEqual(
            quantise.dequantise_value(172, -1.28, 1.27), 0.44, places=9)

    def test_zero_survives_round_trip(self):
        level, _s, _z, _c = quantise.quantise_value(0.0, -1.28, 1.27)
        self.assertAlmostEqual(
            quantise.dequantise_value(level, -1.28, 1.27), 0.0, places=12)

    def test_dequantised_within_half_scale_or_clipped(self):
        art = quantise.quantise_parameters(ORIGINAL_PARAMETERS)
        restored = quantise.dequantise_parameters(art)
        half = art["scale"] / 2 + 1e-12
        for original, back in zip(ORIGINAL_PARAMETERS, restored):
            self.assertLessEqual(abs(back - original), half)
        self.assertEqual(art["clipped_count"], 0)

    def test_pruned_artefact_threshold_and_count(self):
        art = prune.prune_parameters(ORIGINAL_PARAMETERS)
        restored = prune.expand_parameters(art)
        for value in restored:
            self.assertTrue(value == 0.0 or abs(value) >= art["threshold"])
        zeros = sum(1 for v in restored if v == 0.0)
        self.assertEqual(zeros, art["removed_count"])

    def test_manifests_name_parent(self):
        for art in (quantise.quantise_parameters(ORIGINAL_PARAMETERS),
                    prune.prune_parameters(ORIGINAL_PARAMETERS)):
            self.assertEqual(art["parent"]["artefact_hash"],
                             "7a5e8e68a1d04386")
            self.assertEqual(art["parent"]["model_version"], "1.0.0")

    def test_original_reproduces_recorded_figures(self):
        metrics = evaluate(ORIGINAL_PARAMETERS)
        self.assertEqual(metrics["mae_overall"], 2.75)
        self.assertEqual(metrics["mae_fresh"], 3.5)


if __name__ == "__main__":
    unittest.main(verbosity=2)
