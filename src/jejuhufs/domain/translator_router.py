"""Tiered Jeju dialect translation router with telemetry & deterministic fallback.

Chain of responsibility ($0 cost):
  1. Client-provided on-device translation (browser Transformers.js WebGPU/WASM)
  2. Configured backend translator (local Apple Silicon MLX v2 or remote HTTP LRU cache)
  3. Deterministic longest-first Jeju dialect rule normalizer
"""

from __future__ import annotations

import time
from collections import Counter
from dataclasses import dataclass
from typing import Any

from jejuhufs.domain.halal_kb import normalize_jeju_text_rule


@dataclass(frozen=True)
class TranslationResult:
    dialect: str
    standard: str
    source: str
    latency_ms: int


class JejuTranslatorRouter:
    """Routes Jeju -> Standard Korean translation with fallback and live telemetry."""

    def __init__(self, backend: Any = None) -> None:
        self.backend = backend
        self.counts: Counter[str] = Counter()
        self.total_requests: int = 0
        self.total_latency_ms: int = 0

    @property
    def backend_enabled(self) -> bool:
        return bool(self.backend and getattr(self.backend, "model_dir", None))

    def translate(
        self,
        text: str,
        *,
        client_translation: str | None = None,
        client_source: str | None = None,
    ) -> TranslationResult:
        cleaned = (text or "").strip()
        t0 = time.perf_counter()
        self.total_requests += 1

        if client_translation and client_translation.strip():
            std = client_translation.strip()
            src = (client_source or "browser_qwen3_0.6b").strip()
        else:
            std = None
            src = None
            if self.backend_enabled:
                std, src = self.backend.translate_with_source(cleaned)
            if not std:
                std = normalize_jeju_text_rule(cleaned)
                src = "rule_fallback"

        elapsed = int((time.perf_counter() - t0) * 1000)
        self.counts[src or "rule_fallback"] += 1
        self.total_latency_ms += elapsed
        return TranslationResult(
            dialect=cleaned,
            standard=std,
            source=src or "rule_fallback",
            latency_ms=elapsed,
        )

    def metrics_snapshot(self) -> dict[str, Any]:
        avg_ms = round(self.total_latency_ms / self.total_requests, 2) if self.total_requests else 0.0
        return {
            "total_requests": self.total_requests,
            "avg_latency_ms": avg_ms,
            "backend_enabled": self.backend_enabled,
            "by_source": dict(self.counts),
        }
