"""Merge JejuHufs Qwen3-0.6B LoRA in RAM, export to fp16 ONNX (KV-cache), quantize to 4-bit (q4f16), and upload to HF Model Hub.

Produces a Transformers.js v3 compatible repo structure with minimal disk footprint:
  - config.json, generation_config.json, tokenizer.json, tokenizer_config.json
  - onnx/model_q4f16.onnx (4-bit MatMulNBits quantized for browser WebGPU / WASM)

Usage:
  .harness/scratch/onnx-venv/bin/python scripts/export_onnx_q4.py --upload
"""

from __future__ import annotations

import argparse
from pathlib import Path

import torch
from huggingface_hub import HfApi
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

BASE_MODEL_ID = "Qwen/Qwen3-0.6B"


def merge_and_export_onnx(adapter_dir: Path, onnx_root: Path) -> Path:
    onnx_dir = onnx_root / "onnx"
    raw_onnx = onnx_dir / "model.onnx"
    q4_onnx = onnx_dir / "model_q4f16.onnx"
    if q4_onnx.exists():
        print(f"[1-2/4] Quantized ONNX already exists at {q4_onnx}, skipping export.", flush=True)
        return q4_onnx
    if raw_onnx.exists() and raw_onnx.stat().st_size > 1_000_000:
        print(f"[1-2/4] Raw ONNX already exists at {raw_onnx}, reusing for quantization.", flush=True)
        return raw_onnx

    onnx_dir.mkdir(parents=True, exist_ok=True)
    print(f"[1/4] Merging {BASE_MODEL_ID} + {adapter_dir} in RAM (fp16)...", flush=True)
    tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL_ID)
    base_model = AutoModelForCausalLM.from_pretrained(
        BASE_MODEL_ID,
        dtype=torch.float16,
        low_cpu_mem_usage=True,
    )
    model = PeftModel.from_pretrained(base_model, str(adapter_dir))
    merged = model.merge_and_unload()
    merged.eval()

    # Save tokenizer & config files to repo root for Transformers.js v3
    tokenizer.save_pretrained(str(onnx_root))
    merged.config.save_pretrained(str(onnx_root))
    if getattr(merged, "generation_config", None) is not None:
        merged.generation_config.save_pretrained(str(onnx_root))
    print("[1/4] In-RAM merge complete.", flush=True)

    print(f"[2/4] Exporting ONNX (text-generation-with-past, opset=18, fp16) -> {onnx_dir}", flush=True)
    from optimum.exporters.onnx.convert import onnx_export_from_model

    onnx_export_from_model(
        model=merged,
        output=onnx_dir,
        task="text-generation-with-past",
        opset=18,
        dtype="fp16",
        no_post_process=False,
    )
    del merged, model, base_model

    # Clean duplicate tokenizer/config files inside onnx/ subfolder
    for fname in ("tokenizer.json", "tokenizer_config.json", "vocab.json", "merges.txt", "special_tokens_map.json"):
        dup = onnx_dir / fname
        if dup.exists():
            dup.unlink()

    if not raw_onnx.exists():
        raise FileNotFoundError(f"Expected ONNX file not created: {raw_onnx}")
    data_size = (onnx_dir / "model.onnx_data").stat().st_size if (onnx_dir / "model.onnx_data").exists() else 0
    total_mb = (raw_onnx.stat().st_size + data_size) / 1e6
    print(f"[2/4] ONNX fp16 export complete ({total_mb:.1f} MB).", flush=True)
    return raw_onnx


def quantize_q4f16(raw_onnx: Path, onnx_dir: Path) -> Path:
    q4_onnx = onnx_dir / "model_q4f16.onnx"
    if q4_onnx.exists():
        print(f"[3/4] {q4_onnx} already exists ({q4_onnx.stat().st_size / 1e6:.1f} MB).", flush=True)
        return q4_onnx

    print(f"[3/4] Quantizing {raw_onnx.name} -> {q4_onnx.name} (4-bit MatMulNBits)...", flush=True)
    from onnxruntime.quantization import matmul_nbits_quantizer

    quant = matmul_nbits_quantizer.MatMulNBitsQuantizer(
        model=str(raw_onnx),
        block_size=32,
        is_symmetric=True,
        accuracy_level=4,
    )
    quant.process()

    # Remove unquantized fp16 files BEFORE writing q4 model to free disk space
    for leftover in ("model.onnx", "model.onnx_data"):
        p = onnx_dir / leftover
        if p.exists():
            p.unlink()

    quant.model.save_model_to_file(str(q4_onnx), use_external_data_format=False)

    print(f"[3/4] 4-bit quantization complete: {q4_onnx} ({q4_onnx.stat().st_size / 1e6:.1f} MB)", flush=True)
    import onnxruntime as ort

    sess = ort.InferenceSession(str(q4_onnx), providers=["CPUExecutionProvider"])
    print(f"[3/4] Verified ORT load OK: inputs={len(sess.get_inputs())}, outputs={len(sess.get_outputs())}", flush=True)
    del sess
    return q4_onnx


def upload_to_hub(onnx_root: Path, repo_name: str) -> str:
    api = HfApi()
    user = api.whoami()["name"]
    repo_id = f"{user}/{repo_name}"
    print(f"[4/4] Uploading ONNX 4-bit model to free HF Model Hub: https://huggingface.co/{repo_id}", flush=True)
    api.create_repo(repo_id=repo_id, repo_type="model", private=False, exist_ok=True)

    readme = onnx_root / "README.md"
    readme.write_text(
        f"""---
library_name: transformers.js
base_model: Qwen/Qwen3-0.6B
language:
- ko
tags:
- jeju-dialect
- onnx
- transformers.js
- q4f16
license: apache-2.0
---

# {repo_id}

Fine-tuned `Qwen/Qwen3-0.6B` Jeju dialect -> Standard Korean translator (`v2.1-food`: food/halal held-out `chrF++ 83.50`, sealed general `chrF++ 84.23`), quantized to 4-bit ONNX (`onnx/model_q4f16.onnx`) for `$0` in-browser on-device inference via Transformers.js.
""",
        encoding="utf-8",
    )

    api.upload_folder(
        folder_path=str(onnx_root),
        repo_id=repo_id,
        repo_type="model",
        commit_message="Upload Qwen3-0.6B Jeju LoRA v2.1-food 4-bit ONNX (q4f16) for Transformers.js",
    )
    print(f"[4/4] Uploaded successfully: https://huggingface.co/{repo_id}", flush=True)
    return repo_id


def main() -> None:
    parser = argparse.ArgumentParser(description="Export Qwen3-0.6B Jeju LoRA to 4-bit ONNX (q4f16)")
    parser.add_argument("--repo-name", default="jejuhufs-qwen3-0.6b-onnx")
    parser.add_argument(
        "--adapter-dir",
        type=Path,
        default=None,
        help="Path to PEFT adapter directory (default: outputs/qwen3-0.6b-jeju-lora-v2_1-food/final_adapter)",
    )
    parser.add_argument(
        "--onnx-root",
        type=Path,
        default=None,
        help="Output directory for ONNX repo (default: outputs/qwen3-0.6b-jeju-onnx-v2_1-food)",
    )
    parser.add_argument("--upload", action="store_true")
    args = parser.parse_args()

    root = Path(__file__).resolve().parents[1]
    adapter_dir = args.adapter_dir or (root / "outputs" / "qwen3-0.6b-jeju-lora-v2_1-food" / "final_adapter")
    onnx_root = args.onnx_root or (root / "outputs" / "qwen3-0.6b-jeju-onnx-v2_1-food")

    raw_or_q4 = merge_and_export_onnx(adapter_dir, onnx_root)
    if raw_or_q4.name != "model_q4f16.onnx":
        quantize_q4f16(raw_or_q4, onnx_root / "onnx")
    if args.upload:
        upload_to_hub(onnx_root, args.repo_name)


if __name__ == "__main__":
    main()
