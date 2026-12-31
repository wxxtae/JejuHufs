"""Hugging Face Spaces (Free CPU Basic, $0) inference API for JejuHufs Qwen3-0.6B LoRA.

Optimized for 2-vCPU $0 tier:
- Dynamic INT8 Linear quantization (~50% lower RAM, ~2x faster CPU decoding)
- Thread-safe inference lock (prevents 2-vCPU contention on concurrent bursts)
- Bounded LRU response cache (sub-millisecond latency on repeated merchant phrases)
"""

from __future__ import annotations

import os
import threading
import time
from collections import OrderedDict
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

import torch
from fastapi import FastAPI, HTTPException
from peft import PeftModel
from pydantic import BaseModel
from transformers import AutoModelForCausalLM, AutoTokenizer

BASE_MODEL_ID = os.environ.get("BASE_MODEL_ID", "Qwen/Qwen3-0.6B")
ADAPTER_DIR = Path(os.environ.get("ADAPTER_DIR", "/app/adapter"))
USE_INT8 = os.environ.get("USE_INT8", "1") != "0"
CACHE_MAX_SIZE = int(os.environ.get("CACHE_MAX_SIZE", "512"))
MAX_INPUT_CHARS = 256
SYSTEM_PROMPT = (
    "당신은 제주어(제주 방언)를 자연스러운 표준 한국어로 번역하는 전문가입니다. "
    "의미와 어조를 정확히 유지하고 번역문만 출력하세요."
)

_STATE: dict[str, Any] = {
    "model": None,
    "tokenizer": None,
    "ready": False,
    "quantized_int8": False,
    "error": None,
    "total_requests": 0,
    "cache_hits": 0,
}
_INFER_LOCK = threading.Lock()
_CACHE: OrderedDict[str, str] = OrderedDict()


def _load_model() -> None:
    try:
        threads = int(os.environ.get("OMP_NUM_THREADS", "2"))
        torch.set_num_threads(max(1, threads))
        tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL_ID)
        base_model = AutoModelForCausalLM.from_pretrained(
            BASE_MODEL_ID,
            dtype=torch.float32,
            low_cpu_mem_usage=True,
        )
        if ADAPTER_DIR.exists():
            model = PeftModel.from_pretrained(base_model, str(ADAPTER_DIR))
            model = model.merge_and_unload()
        else:
            model = base_model
        model.eval()

        quantized = False
        if USE_INT8:
            try:
                model = torch.ao.quantization.quantize_dynamic(
                    model, {torch.nn.Linear}, dtype=torch.qint8
                )
                quantized = True
            except Exception:
                quantized = False

        _STATE["tokenizer"] = tokenizer
        _STATE["model"] = model
        _STATE["quantized_int8"] = quantized
        _STATE["ready"] = True
    except Exception as exc:
        _STATE["error"] = str(exc)
        _STATE["ready"] = False


@asynccontextmanager
async def lifespan(_app: FastAPI):
    _load_model()
    yield


app = FastAPI(title="JejuHufs Qwen3-0.6B Jeju Dialect Translator", lifespan=lifespan)


class TranslateRequest(BaseModel):
    text: str
    max_new_tokens: int = 96


@app.get("/")
@app.get("/health")
def health() -> dict[str, Any]:
    return {
        "ok": bool(_STATE["ready"]),
        "model": f"{BASE_MODEL_ID}+jeju-lora-v2.1-food",
        "adapter_loaded": ADAPTER_DIR.exists(),
        "quantized_int8": bool(_STATE["quantized_int8"]),
        "cache_size": len(_CACHE),
        "cache_hits": int(_STATE["cache_hits"]),
        "total_requests": int(_STATE["total_requests"]),
        "error": _STATE["error"],
    }


@app.post("/translate")
def translate(req: TranslateRequest) -> dict[str, Any]:
    if not _STATE["ready"] or _STATE["model"] is None or _STATE["tokenizer"] is None:
        raise HTTPException(status_code=503, detail=f"Model not ready: {_STATE['error']}")

    cleaned = req.text.strip()[:MAX_INPUT_CHARS]
    if not cleaned:
        raise HTTPException(status_code=400, detail="text is required")

    _STATE["total_requests"] += 1
    if cleaned in _CACHE:
        _CACHE.move_to_end(cleaned)
        _STATE["cache_hits"] += 1
        return {
            "dialect": cleaned,
            "standard": _CACHE[cleaned],
            "source": "hf_space_qwen3_0.6b_cached",
            "latency_ms": 0,
        }

    t0 = time.perf_counter()
    tokenizer = _STATE["tokenizer"]
    model = _STATE["model"]

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": cleaned},
    ]
    prompt = tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=True,
        enable_thinking=False,
    )
    inputs = tokenizer(prompt, return_tensors="pt")
    with _INFER_LOCK, torch.no_grad():
        output_ids = model.generate(
            **inputs,
            max_new_tokens=max(16, min(req.max_new_tokens, 160)),
            do_sample=False,
            use_cache=True,
            pad_token_id=tokenizer.eos_token_id,
        )
    gen_ids = output_ids[0][inputs["input_ids"].shape[1] :]
    standard = tokenizer.decode(gen_ids, skip_special_tokens=True).strip()
    if "\n" in standard:
        standard = standard.splitlines()[0].strip()
    latency_ms = int((time.perf_counter() - t0) * 1000)

    if standard:
        _CACHE[cleaned] = standard
        if len(_CACHE) > CACHE_MAX_SIZE:
            _CACHE.popitem(last=False)

    return {
        "dialect": cleaned,
        "standard": standard,
        "source": "hf_space_qwen3_0.6b_int8" if _STATE["quantized_int8"] else "hf_space_qwen3_0.6b",
        "latency_ms": latency_ms,
    }
