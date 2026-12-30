"""Convert Hugging Face PEFT LoRA adapter (Colab/Unsloth) to Apple Silicon MLX LoRA format.

Maps:
  base_model.model.model.layers.{i}.{mod}.lora_A.weight (r, in)  -> model.layers.{i}.{mod}.lora_a (in, r)
  base_model.model.model.layers.{i}.{mod}.lora_B.weight (out, r) -> model.layers.{i}.{mod}.lora_b (r, out)
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def convert_peft_key(peft_key: str) -> str:
    key = peft_key
    if key.startswith("base_model.model."):
        key = key[len("base_model.model.") :]
    if key.endswith(".lora_A.weight"):
        return key[: -len(".lora_A.weight")] + ".lora_a"
    if key.endswith(".lora_B.weight"):
        return key[: -len(".lora_B.weight")] + ".lora_b"
    return key


def convert_peft_to_mlx(
    peft_dir: Path,
    mlx_out_dir: Path,
    *,
    mlx_model_id: str = "mlx-community/Qwen3-0.6B-4bit",
    fp16: bool = True,
) -> dict:
    import numpy as np
    from safetensors import safe_open
    from safetensors.numpy import save_file

    peft_cfg = json.loads((peft_dir / "adapter_config.json").read_text(encoding="utf-8"))
    r = int(peft_cfg["r"])
    alpha = float(peft_cfg["lora_alpha"])
    scale = alpha / r

    mlx_tensors: dict[str, np.ndarray] = {}
    layers_seen: set[int] = set()

    with safe_open(str(peft_dir / "adapter_model.safetensors"), framework="numpy") as f:
        for k in f.keys():
            arr = f.get_tensor(k)
            new_k = convert_peft_key(k)
            if new_k.endswith((".lora_a", ".lora_b")):
                arr = np.ascontiguousarray(arr.T)
            if fp16 and arr.dtype == np.float32:
                arr = arr.astype(np.float16)
            mlx_tensors[new_k] = arr
            parts = new_k.split(".")
            if "layers" in parts:
                idx = parts.index("layers")
                if idx + 1 < len(parts) and parts[idx + 1].isdigit():
                    layers_seen.add(int(parts[idx + 1]))

    mlx_out_dir.mkdir(parents=True, exist_ok=True)
    save_file(mlx_tensors, str(mlx_out_dir / "adapters.safetensors"))

    mlx_cfg = {
        "fine_tune_type": "lora",
        "model": mlx_model_id,
        "num_layers": len(layers_seen) if layers_seen else -1,
        "lora_parameters": {
            "rank": r,
            "dropout": float(peft_cfg.get("lora_dropout", 0.0)),
            "scale": scale,
        },
    }
    (mlx_out_dir / "adapter_config.json").write_text(
        json.dumps(mlx_cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return {
        "num_tensors": len(mlx_tensors),
        "num_layers": len(layers_seen),
        "rank": r,
        "scale": scale,
        "out_bytes": (mlx_out_dir / "adapters.safetensors").stat().st_size,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Convert PEFT LoRA adapter to MLX LoRA format.")
    parser.add_argument("--peft-dir", type=Path, required=True)
    parser.add_argument("--mlx-out-dir", type=Path, required=True)
    parser.add_argument("--mlx-model-id", default="mlx-community/Qwen3-0.6B-4bit")
    parser.add_argument("--fp32", action="store_true", help="Keep float32 instead of float16.")
    args = parser.parse_args()

    info = convert_peft_to_mlx(
        args.peft_dir,
        args.mlx_out_dir,
        mlx_model_id=args.mlx_model_id,
        fp16=not args.fp32,
    )
    print(json.dumps(info, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
