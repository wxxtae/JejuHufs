"""Zero-dependency HTTP demo server for JejuHufs integrated prototype.

Serves the interactive web prototype (tourist menu scanner + 3-tier strictness
filter + 3-second Korean Yes/No kitchen card + Arabic Ammiya/SE Asian RTL output
+ merchant QR menu card) using Python's stdlib `ThreadingHTTPServer`.

Optionally loads the local on-device MLX Qwen3-0.6B 4-bit model when invoked
with `--use-mlx`.
"""

from __future__ import annotations

import argparse
import gzip
import json
import os
import re
import threading
from collections import OrderedDict
from concurrent.futures import ThreadPoolExecutor
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse
from urllib.request import Request, urlopen

from jejuhufs.domain.dialogue_engine import (
    MERCHANT_SAMPLE_REPLIES,
    SAMPLE_MENU_BOARDS,
    scan_menu_board,
    translate_dialogue_turn,
)
from jejuhufs.domain.halal_kb import (
    LANG_PROFILES,
    STRICTNESS_LEVELS,
    evaluate_menu_input,
    get_preset_scenarios,
)
from jejuhufs.domain.rafiq_guide import get_rafiq_extensions, get_vendor_menu_guide
from jejuhufs.domain.translator_router import JejuTranslatorRouter

STATIC_DIR = Path(__file__).resolve().parent / "static"
SYSTEM_PROMPT = (
    "당신은 제주어(제주 방언)를 자연스러운 표준 한국어로 번역하는 전문가입니다. "
    "의미와 어조를 정확히 유지하고 번역문만 출력하세요."
)


MODEL_BENCHMARKS: list[dict[str, Any]] = [
    {
        "track": "Pro v2 (Overall #1)",
        "model": "JejuHufs Qwen3-4B LoRA v2 (Stage-2 Data-Centric)",
        "chrf_pp": 87.93,
        "sacrebleu": 84.10,
        "cer_pct": 5.60,
        "exact_match_pct": 54.5,
        "hard_chrf_pp": 79.91,
    },
    {
        "track": "Mobile v2 (SOTA #1)",
        "model": "JejuHufs Qwen3-0.6B LoRA v2 (Data-Centric, 1ep)",
        "chrf_pp": 87.10,
        "sacrebleu": 83.24,
        "cer_pct": 6.11,
        "exact_match_pct": 50.0,
        "hard_chrf_pp": 77.86,
    },
    {
        "track": "Pro (Server #2)",
        "model": "JejuHufs Qwen3-4B LoRA (ckpt-2000, 0.69ep)",
        "chrf_pp": 86.81,
        "sacrebleu": 82.21,
        "cer_pct": 6.04,
        "exact_match_pct": 49.0,
        "hard_chrf_pp": 77.67,
    },
    {
        "track": "Mobile v1 (fp16)",
        "model": "JejuHufs Qwen3-0.6B LoRA v1 (1ep)",
        "chrf_pp": 85.79,
        "sacrebleu": 82.08,
        "cer_pct": 6.66,
        "exact_match_pct": 47.0,
        "hard_chrf_pp": 73.56,
    },
    {
        "track": "Baseline #1",
        "model": "postcn/Jeju-Standard_Korean_Translator (88M)",
        "chrf_pp": 85.15,
        "sacrebleu": 78.18,
        "cer_pct": 6.68,
        "exact_match_pct": 47.0,
        "hard_chrf_pp": 74.58,
    },
]


class OptionalMLXTranslator:
    """Thread-safe wrapper around local Apple Silicon 4-bit MLX Qwen3 (0.6B/4B) models.

    Uses a dedicated single-thread executor so MLX Metal/CPU streams stay bound
    to one consistent thread across `ThreadingHTTPServer` request threads.
    """

    def __init__(self, model_dir: Path | None = None, cache_max_size: int = 256) -> None:
        self.model_dir = model_dir
        self._loaded = False
        self._model: Any = None
        self._tokenizer: Any = None
        self._lock = threading.Lock()
        self._executor: ThreadPoolExecutor | None = None
        self._cache_max_size = max(0, cache_max_size)
        self._cache: OrderedDict[str, str] = OrderedDict()
        dir_str = str(model_dir or "").lower()
        self.source_label = "mlx_qwen3_4b" if "4b" in dir_str else "mlx_qwen3_0.6b"

    def _get_executor(self) -> ThreadPoolExecutor:
        with self._lock:
            if self._executor is None:
                self._executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="mlx-infer")
            return self._executor

    def _load_on_worker(self) -> bool:
        if self._loaded:
            return self._model is not None
        self._loaded = True
        if not self.model_dir or not self.model_dir.exists():
            return False
        try:
            from mlx_lm import load  # type: ignore

            adapter_cfg_path = self.model_dir / "adapter_config.json"
            if adapter_cfg_path.exists() and (self.model_dir / "adapters.safetensors").exists():
                cfg = json.loads(adapter_cfg_path.read_text(encoding="utf-8"))
                base_id = str(cfg.get("model") or "mlx-community/Qwen3-0.6B-4bit")
                if "4b" in base_id.lower():
                    self.source_label = "mlx_qwen3_4b"
                self._model, self._tokenizer = load(base_id, adapter_path=str(self.model_dir))
            else:
                self._model, self._tokenizer = load(str(self.model_dir))
            return True
        except Exception as exc:
            print(f"[MLX load error] {exc}", flush=True)
            self._model = None
            self._tokenizer = None
            return False

    def load(self) -> bool:
        if not self.model_dir or not self.model_dir.exists():
            self._loaded = True
            return False
        return self._get_executor().submit(self._load_on_worker).result()

    def _translate_on_worker(self, cleaned_in: str) -> str | None:
        if not self._load_on_worker() or self._model is None or self._tokenizer is None:
            return None
        try:
            from mlx_lm import generate  # type: ignore
            from mlx_lm.sample_utils import make_logits_processors, make_sampler  # type: ignore

            # Pre-guard rare Jeju culinary terms that 4-bit models can misread
            pre_guards = (
                ("돗궤기", "돼지고기"),
                ("돗고기", "돼지고기"),
                ("돗기름", "돼지기름"),
                ("돗비계", "돼지비계"),
                ("돗뼈", "돼지뼈"),
                ("돗 육수", "돼지 육수"),
                ("ᄀᆞ치", "같이"),
                ("빼곡", "빼고"),
            )
            guarded_input = cleaned_in
            for src_tok, dst_tok in pre_guards:
                if src_tok in guarded_input:
                    guarded_input = guarded_input.replace(src_tok, dst_tok)

            messages = [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": guarded_input},
            ]
            prompt = self._tokenizer.apply_chat_template(
                messages,
                tokenize=False,
                add_generation_prompt=True,
                enable_thinking=False,
            )
            logits_processors = make_logits_processors(repetition_penalty=1.18)
            out = generate(
                self._model,
                self._tokenizer,
                prompt=prompt,
                max_tokens=96,
                sampler=make_sampler(temp=0.0),
                logits_processors=logits_processors,
                verbose=False,
            )
            cleaned = str(out).strip()
            first_line = cleaned.splitlines()[0].strip() if cleaned else ""
            # Guard against 4-bit token repetition loops (e.g. "놔서 놔서 놔서")
            if not first_line or "\ufffd" in first_line or re.search(r"(\S+)\s+\1\s+\1", first_line):
                return None
            return first_line
        except Exception as exc:
            print(f"[MLX infer error] {exc}", flush=True)
            return None

    def translate(self, text: str) -> str | None:
        cleaned_in = (text or "").strip()
        if not cleaned_in or not self.model_dir:
            return None
        with self._lock:
            if self._cache_max_size > 0 and cleaned_in in self._cache:
                self._cache.move_to_end(cleaned_in)
                return self._cache[cleaned_in]
        res = self._get_executor().submit(self._translate_on_worker, cleaned_in).result()
        if res and self._cache_max_size > 0:
            with self._lock:
                self._cache[cleaned_in] = res
                if len(self._cache) > self._cache_max_size:
                    self._cache.popitem(last=False)
        return res

    def translate_with_source(self, text: str) -> tuple[str | None, str | None]:
        out = self.translate(text)
        return (out, self.source_label) if out else (None, None)


class RemoteJejuTranslator:
    """HTTP client for our Hugging Face Spaces Free CPU Qwen3-0.6B inference API."""

    def __init__(
        self,
        api_url: str | None = None,
        timeout_sec: float = 12.0,
        cache_max_size: int = 0,
    ) -> None:
        self.api_url = (api_url or "").strip() or None
        self.timeout_sec = timeout_sec
        self.model_dir = self.api_url  # truthy indicator for handler
        self._cache_max_size = max(0, cache_max_size)
        self._cache: OrderedDict[str, tuple[str, str]] = OrderedDict()

    def translate_with_source(self, text: str) -> tuple[str | None, str | None]:
        if not self.api_url:
            return (None, None)
        cleaned = text.strip()
        if not cleaned:
            return (None, None)
        if self._cache_max_size > 0 and cleaned in self._cache:
            self._cache.move_to_end(cleaned)
            std, src = self._cache[cleaned]
            return (std, f"{src}_cached" if not src.endswith("_cached") else src)

        payload = json.dumps({"text": cleaned}, ensure_ascii=False).encode("utf-8")
        req = Request(
            self.api_url,
            data=payload,
            headers={"Content-Type": "application/json", "Accept": "application/json"},
            method="POST",
        )
        try:
            with urlopen(req, timeout=self.timeout_sec) as resp:
                if getattr(resp, "status", 200) != 200:
                    return (None, None)
                data = json.loads(resp.read().decode("utf-8"))
                std = str(data.get("standard", "")).strip()
                src = str(data.get("source", "hf_space_qwen3_0.6b")).strip()
                if std:
                    if self._cache_max_size > 0:
                        self._cache[cleaned] = (std, src)
                        if len(self._cache) > self._cache_max_size:
                            self._cache.popitem(last=False)
                    return (std, src)
                return (None, None)
        except Exception:
            return (None, None)


DEFAULT_OPENGATEWAY_BASE_URL = "https://apis.opengateway.ai/v1"
DEFAULT_OPENGATEWAY_OCR_MODEL = "deepseek/deepseek-v4.1-flash-eco"
MENU_OCR_PROMPT = (
    "사진 속 한국어(제주어 포함) 메뉴명과 가격만 한 줄에 하나씩(예: 몸국 11,000) 추출하세요. "
    "가격이 보이지 않으면 메뉴명만 적으세요. "
    "가게 이름, 안내 문구, 번호, 마크다운, 다른 언어 설명은 절대 쓰지 마세요."
)


def _clean_ocr_menu_text(raw: str) -> str:
    text = raw.strip()
    if text.startswith("```"):
        text = re.sub(r"^```[a-zA-Z0-9_-]*\n?", "", text)
        text = re.sub(r"\n?```$", "", text)
    lines = []
    for ln in text.splitlines():
        cleaned = re.sub(r"^[\s\-\*\u2022\d.)]+", "", ln).strip()
        if cleaned:
            lines.append(cleaned)
    return "\n".join(lines)


def ocr_menu_image(
    image_data_url: str,
    *,
    api_key: str | None = None,
    base_url: str | None = None,
    model: str | None = None,
    timeout_sec: float = 25.0,
) -> tuple[dict[str, Any], HTTPStatus]:
    """Extract Korean/Jeju menu lines from a menu photo via OpenGateway Vision API."""
    key = (api_key or os.environ.get("OPENGATEWAY_API_KEY") or os.environ.get("VISION_API_KEY") or "").strip()
    if not key:
        return (
            {
                "ok": False,
                "code": "NO_API_KEY",
                "error": "OPENGATEWAY_API_KEY is not configured on the server.",
            },
            HTTPStatus.SERVICE_UNAVAILABLE,
        )

    url_str = image_data_url.strip()
    if not url_str.startswith("data:image/"):
        return (
            {"ok": False, "code": "INVALID_IMAGE", "error": "image_data_url must be a data:image/* base64 URL."},
            HTTPStatus.BAD_REQUEST,
        )
    if len(url_str) > 4_000_000:
        return (
            {"ok": False, "code": "IMAGE_TOO_LARGE", "error": "Image payload exceeds 4MB limit."},
            HTTPStatus.REQUEST_ENTITY_TOO_LARGE,
        )

    endpoint_base = (base_url or os.environ.get("OPENGATEWAY_BASE_URL") or DEFAULT_OPENGATEWAY_BASE_URL).rstrip("/")
    target_model = (model or os.environ.get("OPENGATEWAY_OCR_MODEL") or DEFAULT_OPENGATEWAY_OCR_MODEL).strip()
    payload = {
        "model": target_model,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": MENU_OCR_PROMPT},
                    {"type": "image_url", "image_url": {"url": url_str}},
                ],
            }
        ],
        "temperature": 0.0,
        "max_tokens": 1536,
    }
    req = Request(
        f"{endpoint_base}/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {key}",
        },
        method="POST",
    )
    try:
        with urlopen(req, timeout=timeout_sec) as resp:
            if resp.status != 200:
                return (
                    {"ok": False, "code": "UPSTREAM_ERROR", "error": f"Upstream status {resp.status}"},
                    HTTPStatus.BAD_GATEWAY,
                )
            data = json.loads(resp.read().decode("utf-8"))
        choices = data.get("choices") or []
        content = ""
        if choices and isinstance(choices[0], dict):
            msg = choices[0].get("message") or {}
            content = str(msg.get("content") or "").strip()
        cleaned = _clean_ocr_menu_text(content)
        lines = [ln for ln in cleaned.splitlines() if ln.strip()]
        if not lines:
            return (
                {"ok": False, "code": "EMPTY_OCR", "error": "No menu items were detected in the image."},
                HTTPStatus.OK,
            )
        return (
            {
                "ok": True,
                "raw_menu": cleaned,
                "lines": lines,
                "model": target_model,
                "source": "opengateway_vision",
            },
            HTTPStatus.OK,
        )
    except Exception as exc:  # noqa: BLE001
        return (
            {"ok": False, "code": "UPSTREAM_ERROR", "error": f"Vision OCR request failed: {type(exc).__name__}"},
            HTTPStatus.BAD_GATEWAY,
        )


_LANG_NAMES_FOR_TRANSLATION: dict[str, str] = {
    "ar_gulf": "Gulf Arabic (Khaleeji colloquial Ammiya)",
    "ar_egypt": "Egyptian Arabic (Masri colloquial Ammiya)",
    "ar_levant": "Levantine Arabic (Shami colloquial Ammiya)",
    "ar_msa": "Modern Standard Arabic (Fusha)",
    "id": "Indonesian (Bahasa Indonesia)",
    "ms": "Malay (Bahasa Melayu)",
    "en": "English",
    "ko": "polite Korean",
}


def _parse_json_object(raw: str) -> dict[str, Any] | None:
    """Safely extract and parse a JSON object from an LLM response."""
    text = (raw or "").strip()
    if not text:
        return None
    if text.startswith("```"):
        text = re.sub(r"^```[a-zA-Z0-9_-]*\n?", "", text)
        text = re.sub(r"\n?```$", "", text).strip()
    try:
        parsed = json.loads(text)
        return parsed if isinstance(parsed, dict) else None
    except json.JSONDecodeError:
        pass
    match = re.search(r"\{.*\}", text, flags=re.DOTALL)
    if not match:
        return None
    try:
        parsed = json.loads(match.group(0))
        return parsed if isinstance(parsed, dict) else None
    except json.JSONDecodeError:
        return None


def generate_tourist_turn_opengateway(
    text: str,
    source_lang: str,
    dish_name: str = "",
    *,
    api_key: str | None = None,
    base_url: str | None = None,
    model: str | None = None,
    timeout_sec: float = 12.0,
) -> dict[str, Any] | None:
    """Translate a tourist question faithfully and generate tailored Korean quick-reply options."""
    key = (api_key or os.environ.get("OPENGATEWAY_API_KEY") or os.environ.get("VISION_API_KEY") or "").strip()
    if not key or not (text or "").strip():
        return None
    endpoint_base = (base_url or os.environ.get("OPENGATEWAY_BASE_URL") or DEFAULT_OPENGATEWAY_BASE_URL).rstrip("/")
    target_model = (
        model
        or os.environ.get("OPENGATEWAY_TRANSLATE_MODEL")
        or os.environ.get("OPENGATEWAY_OCR_MODEL")
        or DEFAULT_OPENGATEWAY_OCR_MODEL
    ).strip()
    src_label = _LANG_NAMES_FOR_TRANSLATION.get(source_lang, source_lang)
    dish_ctx = f"Dish being asked about: {dish_name.strip()}" if dish_name and dish_name.strip() else "Dish: general order"
    system_prompt = (
        "You translate restaurant questions from a tourist in Jeju Island into polite Korean and natural respectful Jeju dialect, "
        "and create 3 to 4 quick-tap reply buttons tailored strictly to THAT exact question for the Korean merchant.\n"
        f"Tourist language: {src_label}\n"
        f"{dish_ctx}\n"
        "Rules:\n"
        "1. Translate FAITHFULLY. Preserve every interrogative, nuance, and scope "
        "(e.g. 'أي نوع من اللحم فيه؟' -> '어떤 종류의 고기가 들어가나요?', NEVER rewrite an open question into a pork-only yes/no question).\n"
        "2. Generate 3 or 4 realistic, concise merchant reply_options directly answering the translated question.\n"
        "3. Each option MUST have: tone ('safe', 'opt', or 'risk'), label_ko (short Korean button text <= 18 chars), "
        "label_tourist (short translation in the tourist's language <= 28 chars), reply_ko (full polite Korean sentence sent when tapped).\n"
        "4. Use 'risk' for pork, lard, cooking alcohol (mirin/soju), pork cross-contamination, or severe allergens; "
        "'opt' for beef/chicken/other unverified land meat, customization, or neutral info; 'safe' for clearly free/harmless answers.\n"
        "5. Never use or claim 'halal', 'حلال', or '할랄' anywhere in your JSON.\n"
        "6. Output ONLY a single valid JSON object with keys: "
        "detected_intent, merchant_korean, merchant_jeju, reply_options."
    )
    payload = {
        "model": target_model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": text.strip()},
        ],
        "response_format": {"type": "json_object"},
        "temperature": 0.0,
        "max_tokens": 512,
    }
    req = Request(
        f"{endpoint_base}/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"},
        method="POST",
    )
    try:
        with urlopen(req, timeout=timeout_sec) as resp:
            if resp.status != 200:
                print(f"[opengateway tourist] HTTP_{resp.status}", flush=True)
                return None
            data = json.loads(resp.read().decode("utf-8"))
        choices = data.get("choices") or []
        if choices and isinstance(choices[0], dict):
            content = str((choices[0].get("message") or {}).get("content") or "").strip()
            parsed = _parse_json_object(content)
            if parsed is None:
                print("[opengateway tourist] INVALID_JSON", flush=True)
            return parsed
    except Exception as exc:  # noqa: BLE001
        print(f"[opengateway tourist] {type(exc).__name__}", flush=True)
        return None
    return None


def generate_merchant_reply_opengateway(
    merchant_korean: str,
    target_lang: str,
    question_korean: str = "",
    dish_name: str = "",
    *,
    api_key: str | None = None,
    base_url: str | None = None,
    model: str | None = None,
    timeout_sec: float = 12.0,
) -> dict[str, Any] | None:
    """Turn a decoded Korean merchant reply into a contextual tourist-language answer JSON."""
    key = (api_key or os.environ.get("OPENGATEWAY_API_KEY") or os.environ.get("VISION_API_KEY") or "").strip()
    if not key or not (merchant_korean or "").strip():
        return None
    endpoint_base = (base_url or os.environ.get("OPENGATEWAY_BASE_URL") or DEFAULT_OPENGATEWAY_BASE_URL).rstrip("/")
    target_model = (
        model
        or os.environ.get("OPENGATEWAY_TRANSLATE_MODEL")
        or os.environ.get("OPENGATEWAY_OCR_MODEL")
        or DEFAULT_OPENGATEWAY_OCR_MODEL
    ).strip()
    tgt_label = _LANG_NAMES_FOR_TRANSLATION.get(target_lang, target_lang)
    ctx_parts = []
    if dish_name and dish_name.strip():
        ctx_parts.append(f"Dish: {dish_name.strip()}")
    if question_korean and question_korean.strip():
        ctx_parts.append(f"Tourist asked (Korean): {question_korean.strip()}")
    ctx_parts.append(f"Merchant replied (Korean): {merchant_korean.strip()}")
    system_prompt = (
        f"You are interpreting a Jeju restaurant merchant's reply into natural {tgt_label} for a tourist.\n"
        "Rules:\n"
        "1. Answer the tourist's ACTUAL question directly and faithfully based on the merchant's reply.\n"
        "2. Set traffic_light to: 'red' if pork, lard, cooking alcohol (mirin/soju), or pork cross-contamination is confirmed; "
        "'yellow' if beef/chicken/other land meat is mentioned (note slaughter certification is unverified), or conditional/unclear; "
        "'green' if clearly safe for the question (e.g. seafood/veg only, not spicy, no pork/alcohol, request happily accepted).\n"
        "3. Never claim or output the words 'halal', 'حلال', or '할랄' anywhere.\n"
        "4. Output ONLY a single valid JSON object with keys: tourist_reply, literal_translation, traffic_light."
    )
    payload = {
        "model": target_model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": "\n".join(ctx_parts)},
        ],
        "response_format": {"type": "json_object"},
        "temperature": 0.0,
        "max_tokens": 384,
    }
    req = Request(
        f"{endpoint_base}/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"},
        method="POST",
    )
    try:
        with urlopen(req, timeout=timeout_sec) as resp:
            if resp.status != 200:
                print(f"[opengateway merchant] HTTP_{resp.status}", flush=True)
                return None
            data = json.loads(resp.read().decode("utf-8"))
        choices = data.get("choices") or []
        if choices and isinstance(choices[0], dict):
            content = str((choices[0].get("message") or {}).get("content") or "").strip()
            parsed = _parse_json_object(content)
            if parsed is None:
                print("[opengateway merchant] INVALID_JSON", flush=True)
            return parsed
    except Exception as exc:  # noqa: BLE001
        print(f"[opengateway merchant] {type(exc).__name__}", flush=True)
        return None
    return None


def translate_text_opengateway(
    text: str,
    source_lang: str,
    target_lang: str,
    *,
    api_key: str | None = None,
    base_url: str | None = None,
    model: str | None = None,
    timeout_sec: float = 10.0,
) -> str | None:
    """Translate free-form restaurant dialogue via OpenGateway ($0 key-gated, graceful None fallback)."""
    key = (api_key or os.environ.get("OPENGATEWAY_API_KEY") or os.environ.get("VISION_API_KEY") or "").strip()
    if not key or not text.strip():
        return None
    endpoint_base = (base_url or os.environ.get("OPENGATEWAY_BASE_URL") or DEFAULT_OPENGATEWAY_BASE_URL).rstrip("/")
    target_model = (
        model
        or os.environ.get("OPENGATEWAY_TRANSLATE_MODEL")
        or os.environ.get("OPENGATEWAY_OCR_MODEL")
        or DEFAULT_OPENGATEWAY_OCR_MODEL
    ).strip()
    src_label = _LANG_NAMES_FOR_TRANSLATION.get(source_lang, source_lang)
    tgt_label = _LANG_NAMES_FOR_TRANSLATION.get(target_lang, target_lang)
    prompt = (
        f"Translate the following restaurant sentence from {src_label} to natural {tgt_label}. "
        "Output ONLY the translated sentence with no quotes, markdown, or explanations. "
        "Never add or claim 'halal' or 'حلال' unless explicitly certified."
    )
    payload = {
        "model": target_model,
        "messages": [
            {"role": "system", "content": prompt},
            {"role": "user", "content": text.strip()},
        ],
        "temperature": 0.0,
        "max_tokens": 256,
    }
    req = Request(
        f"{endpoint_base}/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"},
        method="POST",
    )
    try:
        with urlopen(req, timeout=timeout_sec) as resp:
            if resp.status != 200:
                return None
            data = json.loads(resp.read().decode("utf-8"))
        choices = data.get("choices") or []
        if choices and isinstance(choices[0], dict):
            content = str((choices[0].get("message") or {}).get("content") or "").strip()
            return content or None
    except Exception:  # noqa: BLE001
        return None
    return None


def make_handler(translator: Any) -> type[BaseHTTPRequestHandler]:
    router = JejuTranslatorRouter(translator)

    class DemoHandler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
            return

        def _accepts_gzip(self) -> bool:
            enc = self.headers.get("Accept-Encoding", "") if self.headers else ""
            return "gzip" in enc.lower()

        def _send_json(
            self,
            payload: Any,
            status: int = HTTPStatus.OK,
            cache_control: str = "no-store",
        ) -> None:
            raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            use_gzip = len(raw) >= 1024 and self._accepts_gzip()
            body = gzip.compress(raw, compresslevel=5) if use_gzip else raw
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            if use_gzip:
                self.send_header("Content-Encoding", "gzip")
                self.send_header("Vary", "Accept-Encoding")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", cache_control)
            self.end_headers()
            self.wfile.write(body)

        def _send_file(
            self,
            path: Path,
            content_type: str,
            cache_control: str = "no-cache",
        ) -> None:
            if not path.exists():
                self.send_error(HTTPStatus.NOT_FOUND)
                return
            raw = path.read_bytes()
            compressible = content_type.startswith(
                ("text/", "application/javascript", "application/manifest+json", "image/svg+xml")
            )
            use_gzip = compressible and len(raw) >= 1024 and self._accepts_gzip()
            body = gzip.compress(raw, compresslevel=5) if use_gzip else raw
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", content_type)
            if use_gzip:
                self.send_header("Content-Encoding", "gzip")
                self.send_header("Vary", "Accept-Encoding")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", cache_control)
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            asset_cache = "public, max-age=86400, stale-while-revalidate=604800"
            if parsed.path in ("/", "/index.html", "/app"):
                self._send_file(STATIC_DIR / "app.html", "text/html; charset=utf-8", "no-cache")
                return
            if parsed.path == "/draft-a":
                self._send_file(STATIC_DIR / "draft-a.html", "text/html; charset=utf-8", "no-cache")
                return
            if parsed.path == "/draft-b":
                self._send_file(STATIC_DIR / "draft-b.html", "text/html; charset=utf-8", "no-cache")
                return
            if parsed.path == "/draft-c":
                self._send_file(STATIC_DIR / "draft-c.html", "text/html; charset=utf-8", "no-cache")
                return
            if parsed.path == "/legacy":
                self._send_file(STATIC_DIR / "index.html", "text/html; charset=utf-8", "no-cache")
                return
            if parsed.path == "/tokens.css":
                self._send_file(STATIC_DIR / "tokens.css", "text/css; charset=utf-8", asset_cache)
                return
            if parsed.path == "/manifest.webmanifest":
                self._send_file(STATIC_DIR / "manifest.webmanifest", "application/manifest+json; charset=utf-8", asset_cache)
                return
            if parsed.path == "/sw.js":
                self._send_file(STATIC_DIR / "sw.js", "application/javascript; charset=utf-8", "no-cache")
                return
            if parsed.path == "/assets/hareubang.svg":
                self._send_file(STATIC_DIR / "assets" / "hareubang.svg", "image/svg+xml; charset=utf-8", asset_cache)
                return
            if parsed.path == "/assets/rafiq-icon.webp":
                self._send_file(STATIC_DIR / "assets" / "rafiq-icon.webp", "image/webp", asset_cache)
                return
            if parsed.path == "/assets/rafiq-icon.png":
                self._send_file(STATIC_DIR / "assets" / "rafiq-icon.png", "image/png", asset_cache)
                return
            if parsed.path.startswith("/assets/foods/") or parsed.path.startswith("/assets/spots/"):
                subdir, fname = parsed.path.removeprefix("/assets/").split("/", 1)
                if re.fullmatch(r"[a-z0-9_-]+\.(webp|png|jpg|jpeg)", fname):
                    ext = fname.rsplit(".", 1)[1].lower()
                    ctype = {
                        "webp": "image/webp",
                        "png": "image/png",
                        "jpg": "image/jpeg",
                        "jpeg": "image/jpeg",
                    }[ext]
                    self._send_file(STATIC_DIR / "assets" / subdir / fname, ctype, asset_cache)
                    return
                self.send_error(HTTPStatus.NOT_FOUND)
                return
            if parsed.path == "/api/meta":
                self._send_json(
                    {
                        "presets": get_preset_scenarios(),
                        "menu_boards": SAMPLE_MENU_BOARDS,
                        "merchant_sample_replies": MERCHANT_SAMPLE_REPLIES,
                        "strictness_levels": list(STRICTNESS_LEVELS.values()),
                        "languages": [
                            {
                                "code": v["code"],
                                "name": v["name"],
                                "short": v["short"],
                                "dir": v["dir"],
                            }
                            for v in LANG_PROFILES.values()
                        ],
                        "mlx_enabled": translator.model_dir is not None,
                        "model_benchmarks": MODEL_BENCHMARKS,
                    }
                )
                return
            if parsed.path == "/api/menu-boards":
                self._send_json(
                    {
                        "menu_boards": SAMPLE_MENU_BOARDS,
                        "merchant_sample_replies": MERCHANT_SAMPLE_REPLIES,
                    },
                    cache_control="public, max-age=300",
                )
                return
            if parsed.path == "/api/extensions":
                qs = parse_qs(parsed.query)
                lang = qs.get("lang", ["ar_gulf"])[0]
                self._send_json(get_rafiq_extensions(lang), cache_control="public, max-age=300")
                return
            if parsed.path == "/api/vendor-guide":
                qs = parse_qs(parsed.query)
                board_id = qs.get("board_id", [""])[0].strip()
                lang = qs.get("lang", ["ar_gulf"])[0]
                strictness = qs.get("strictness", ["standard"])[0]
                guide = get_vendor_menu_guide(board_id, target_lang=lang, strictness=strictness)
                if guide is None:
                    self._send_json({"error": "Unknown board_id"}, status=HTTPStatus.NOT_FOUND)
                    return
                self._send_json(guide)
                return
            if parsed.path == "/health":
                self._send_json({"ok": True})
                return
            if parsed.path == "/api/metrics":
                self._send_json(router.metrics_snapshot())
                return
            self.send_error(HTTPStatus.NOT_FOUND)

        def do_POST(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            if parsed.path not in ("/api/evaluate", "/api/scan-menu", "/api/ocr-menu", "/api/dialogue", "/api/translate"):
                self.send_error(HTTPStatus.NOT_FOUND)
                return
            length = int(self.headers.get("Content-Length", "0"))
            body = self.rfile.read(length) if length > 0 else b"{}"
            try:
                data = json.loads(body.decode("utf-8"))
            except json.JSONDecodeError:
                self._send_json({"error": "Invalid JSON"}, status=HTTPStatus.BAD_REQUEST)
                return

            if parsed.path == "/api/ocr-menu":
                image_data_url = str(data.get("image_data_url", "")).strip()
                if not image_data_url:
                    self._send_json({"ok": False, "error": "image_data_url is required"}, status=HTTPStatus.BAD_REQUEST)
                    return
                res_body, status = ocr_menu_image(image_data_url)
                self._send_json(res_body, status=status)
                return

            if parsed.path == "/api/translate":
                text = str(data.get("text", "")).strip()
                if not text:
                    self._send_json({"error": "text is required"}, status=HTTPStatus.BAD_REQUEST)
                    return
                tr = router.translate(
                    text,
                    client_translation=str(data.get("model_translation") or "").strip() or None,
                    client_source=str(data.get("translation_source") or "").strip() or None,
                )
                self._send_json(
                    {
                        "dialect": tr.dialect,
                        "standard": tr.standard,
                        "source": tr.source,
                        "latency_ms": tr.latency_ms,
                    }
                )
                return

            if parsed.path == "/api/scan-menu":
                raw_menu = str(data.get("raw_menu", "")).strip()
                if not raw_menu:
                    self._send_json({"error": "raw_menu is required"}, status=HTTPStatus.BAD_REQUEST)
                    return

                def _menu_jeju_translator(dish_line: str) -> tuple[str, str]:
                    tr_res = router.translate(dish_line)
                    return tr_res.standard, tr_res.source

                res = scan_menu_board(
                    raw_menu_text=raw_menu,
                    target_lang=str(data.get("target_lang", "ar_gulf")),
                    strictness=str(data.get("strictness", "standard")),
                    translator_fn=_menu_jeju_translator,
                )
                self._send_json(res)
                return

            if parsed.path == "/api/dialogue":
                speaker = str(data.get("speaker", "tourist"))
                text = str(data.get("text", "")).strip()
                if not text:
                    self._send_json({"error": "text is required"}, status=HTTPStatus.BAD_REQUEST)
                    return
                model_translation = None
                model_source = None
                if speaker == "merchant":
                    tr = router.translate(
                        text,
                        client_translation=str(data.get("model_translation") or "").strip() or None,
                        client_source=str(data.get("translation_source") or "").strip() or None,
                    )
                    if tr.source != "rule_fallback":
                        model_translation = tr.standard
                        model_source = tr.source
                has_og_key = bool(
                    (os.environ.get("OPENGATEWAY_API_KEY") or os.environ.get("VISION_API_KEY") or "").strip()
                )
                diag_error: list[str | None] = [None]

                def _tracked_tourist_fn(t: str, lang_c: str, d_name: str) -> dict[str, Any] | None:
                    if not has_og_key:
                        diag_error[0] = "NO_API_KEY"
                        return None
                    out = generate_tourist_turn_opengateway(t, lang_c, d_name)
                    if out is None:
                        diag_error[0] = "MODEL_FAILED"
                    return out

                def _tracked_merchant_fn(m_ko: str, lang_c: str, q_ko: str, d_name: str) -> dict[str, Any] | None:
                    if not has_og_key:
                        diag_error[0] = "NO_API_KEY"
                        return None
                    out = generate_merchant_reply_opengateway(m_ko, lang_c, q_ko, d_name)
                    if out is None:
                        diag_error[0] = "MODEL_FAILED"
                    return out

                res = translate_dialogue_turn(
                    speaker=speaker,
                    text=text,
                    target_lang=str(data.get("target_lang", "ar_gulf")),
                    dish_name=str(data.get("dish_name", "")),
                    tone=str(data.get("tone", "jeju")),
                    model_translation=model_translation,
                    translation_source=model_source,
                    free_translator_fn=translate_text_opengateway if has_og_key else None,
                    question_context=str(data.get("question_text", "")).strip(),
                    tourist_model_fn=_tracked_tourist_fn,
                    merchant_model_fn=_tracked_merchant_fn,
                )
                if res.get("model_error") is None and diag_error[0] is not None:
                    res["model_error"] = diag_error[0]
                self._send_json(res)
                return

            text = str(data.get("text", "")).strip()
            if not text:
                self._send_json({"error": "text is required"}, status=HTTPStatus.BAD_REQUEST)
                return

            strictness = str(data.get("strictness", "standard"))
            target_lang = str(data.get("target_lang", "ar_gulf"))
            kitchen_answers = data.get("kitchen_answers") or {}
            if not isinstance(kitchen_answers, dict):
                kitchen_answers = {}

            model_translation = None
            if getattr(translator, "model_dir", None):
                model_translation, _ = translator.translate_with_source(text)
            result = evaluate_menu_input(
                text=text,
                strictness=strictness,
                target_lang=target_lang,
                kitchen_answers=kitchen_answers,
                model_translation=model_translation,
            )
            self._send_json(result)

    return DemoHandler


def main() -> None:
    parser = argparse.ArgumentParser(description="Run JejuHufs integrated prototype server")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--use-mlx", action="store_true", help="Enable local Qwen3-4B/0.6B MLX inference")
    parser.add_argument(
        "--mlx-dir",
        default=str(Path(__file__).resolve().parents[3] / "outputs" / "mlx-qwen3-4b-v2_1-food"),
    )
    args = parser.parse_args()

    if args.use_mlx:
        translator: Any = OptionalMLXTranslator(Path(args.mlx_dir))
        print(f"Warming up MLX model from {args.mlx_dir} ...", flush=True)
        loaded_ok = translator.load()
        mode_desc = f"{translator.source_label}" if loaded_ok else "mlx_load_failed_fallback"
    elif os.environ.get("JEJU_MODEL_API_URL"):
        translator = RemoteJejuTranslator(os.environ.get("JEJU_MODEL_API_URL"), cache_max_size=256)
        mode_desc = "remote_hf_space"
    else:
        translator = OptionalMLXTranslator(None)
        mode_desc = "rule_fallback"
    server = ThreadingHTTPServer((args.host, args.port), make_handler(translator))
    print(f"JejuHufs demo server running at http://{args.host}:{args.port} (engine={mode_desc})", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
