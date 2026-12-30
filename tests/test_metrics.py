"""Unit tests for Jeju dialect evaluation metrics."""

from __future__ import annotations

import unittest

from jejuhufs.eval.metrics import corpus_cer, corpus_chrf_pp, evaluate_predictions, exact_match_rate


class MetricsTests(unittest.TestCase):
    def test_perfect_predictions(self) -> None:
        refs = ["그러니까 제주도는 돌멩이가 많아서", "어서 오세요"]
        self.assertEqual(corpus_cer(refs, refs), 0.0)
        self.assertEqual(exact_match_rate(refs, refs), 100.0)
        self.assertAlmostEqual(corpus_chrf_pp(refs, refs), 100.0, places=2)

    def test_partial_predictions_and_difficulty_breakdown(self) -> None:
        refs = ["어 그거 튀겨서", "어서 오세요"]
        preds = ["어 그거 튀겨서", "어서 오십쇼"]
        diffs = ["hard", "easy"]
        res = evaluate_predictions(preds, refs, diffs)
        self.assertEqual(res["n"], 2)
        self.assertEqual(res["exact_match_pct"], 50.0)
        self.assertGreater(res["chrf_pp"], 50.0)
        self.assertIn("hard", res["by_difficulty"])
        self.assertIn("easy", res["by_difficulty"])
        self.assertEqual(res["by_difficulty"]["hard"]["exact_match_pct"], 100.0)


if __name__ == "__main__":
    unittest.main()
