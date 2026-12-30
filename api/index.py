"""Vercel Python Serverless Function entrypoint for JejuHufs (Hobby $0 compatible).

Defines a top-level `class handler(BaseHTTPRequestHandler)` so Vercel's Python
runtime AST detector recognizes the entrypoint cleanly while reusing all routes
from `jejuhufs.web.demo_server`.
"""

from __future__ import annotations

import os
import sys
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlparse

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from jejuhufs.web.demo_server import RemoteJejuTranslator, make_handler  # noqa: E402

# Calls our Hugging Face Free CPU Space Qwen3-0.6B model when JEJU_MODEL_API_URL is set
_TRANSLATOR = RemoteJejuTranslator(
    api_url=os.environ.get("JEJU_MODEL_API_URL"),
    timeout_sec=float(os.environ.get("JEJU_MODEL_TIMEOUT_SEC", "12")),
    cache_max_size=256,
)
_BaseHandler = make_handler(_TRANSLATOR)


class handler(_BaseHandler, BaseHTTPRequestHandler):  # noqa: N801
    """Vercel serverless HTTP handler with rewrite-path restoration."""

    def _restore_original_path(self) -> None:
        parsed = urlparse(self.path)
        qs = parse_qs(parsed.query, keep_blank_values=True)
        if "__path" in qs:
            target = qs.pop("__path")[0] or "/"
            if not target.startswith("/"):
                target = "/" + target
            rest = urlencode(qs, doseq=True)
            self.path = f"{target}?{rest}" if rest else target
            return
        # Fallback headers set by Vercel proxy
        for hdr in ("x-invoke-path", "x-forwarded-uri", "x-matched-path"):
            val = self.headers.get(hdr)
            if val and val != "/api/index":
                self.path = val
                return

    def do_GET(self) -> None:  # noqa: N802
        self._restore_original_path()
        super().do_GET()

    def do_POST(self) -> None:  # noqa: N802
        self._restore_original_path()
        super().do_POST()
