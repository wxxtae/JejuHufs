"""Unit tests for $0 architecture optimizations (remote LRU cache & benchmark metadata)."""

from __future__ import annotations

import json
import unittest
from unittest.mock import patch

from jejuhufs.domain.translator_router import JejuTranslatorRouter
from jejuhufs.web.demo_server import MODEL_BENCHMARKS, RemoteJejuTranslator


class _FakeResponse:
    def __init__(self, payload: dict) -> None:
        self.status = 200
        self._raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")

    def read(self) -> bytes:
        return self._raw

    def __enter__(self) -> _FakeResponse:
        return self

    def __exit__(self, *args: object) -> None:
        return None


class ArchitectureOptimizationTests(unittest.TestCase):
    def test_remote_translator_lru_cache_avoids_duplicate_http_calls(self) -> None:
        tr = RemoteJejuTranslator(api_url="https://example.invalid/translate", cache_max_size=2)
        with patch("jejuhufs.web.demo_server.urlopen") as mock_open:
            mock_open.return_value = _FakeResponse(
                {"standard": "돼지 육수 안 들어갑니다.", "source": "hf_space_qwen3_0.6b_int8"}
            )
            std1, src1 = tr.translate_with_source("돗 육수 안 들엄수다")
            std2, src2 = tr.translate_with_source("돗 육수 안 들엄수다")

        self.assertEqual(mock_open.call_count, 1)
        self.assertEqual(std1, "돼지 육수 안 들어갑니다.")
        self.assertEqual(src1, "hf_space_qwen3_0.6b_int8")
        self.assertEqual(std2, "돼지 육수 안 들어갑니다.")
        self.assertEqual(src2, "hf_space_qwen3_0.6b_int8_cached")

    def test_model_benchmarks_exposes_two_track_leaderboard(self) -> None:
        tracks = [m["track"] for m in MODEL_BENCHMARKS]
        self.assertIn("Mobile v2 (SOTA #1)", tracks)
        self.assertIn("Pro (Server #2)", tracks)
        sota = next(m for m in MODEL_BENCHMARKS if m["track"] == "Mobile v2 (SOTA #1)")
        self.assertGreater(sota["chrf_pp"], 87.0)
        self.assertGreater(sota["hard_chrf_pp"], 77.5)

    def test_translator_router_fallback_and_telemetry(self) -> None:
        router = JejuTranslatorRouter(backend=None)
        r1 = router.translate("돗고기 안 들엄수다")
        self.assertEqual(r1.source, "rule_fallback")
        self.assertIn("돼지", r1.standard)

        r2 = router.translate(
            "돗고기 안 들엄수다",
            client_translation="돼지고기 안 들어갑니다.",
            client_source="browser_qwen3_0.6b_onnx",
        )
        self.assertEqual(r2.source, "browser_qwen3_0.6b_onnx")
        snap = router.metrics_snapshot()
        self.assertEqual(snap["total_requests"], 2)
        self.assertEqual(snap["by_source"]["rule_fallback"], 1)
        self.assertEqual(snap["by_source"]["browser_qwen3_0.6b_onnx"], 1)


if __name__ == "__main__":
    unittest.main()
