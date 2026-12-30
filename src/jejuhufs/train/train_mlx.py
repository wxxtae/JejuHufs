"""Local Apple Silicon (16GB RAM) MLX LoRA trainer for ultra-lightweight Jeju models.

Prepares MLX chat JSONL files (train.jsonl / valid.jsonl) from data/processed/
and launches `mlx_lm lora` for fast on-device fine-tuning.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path


def prepare_mlx_data(
    train_src: Path,
    val_src: Path,
    mlx_dir: Path,
    *,
    max_train: int | None = None,
    max_val: int | None = None,
) -> tuple[int, int]:
    mlx_dir.mkdir(parents=True, exist_ok=True)

    def _copy_messages(src: Path, dst: Path, limit: int | None) -> int:
        count = 0
        with src.open("r", encoding="utf-8") as fin, dst.open("w", encoding="utf-8") as fout:
            for line in fin:
                if not line.strip():
                    continue
                row = json.loads(line)
                fout.write(json.dumps({"messages": row["messages"]}, ensure_ascii=False) + "\n")
                count += 1
                if limit and count >= limit:
                    break
        return count

    n_train = _copy_messages(train_src, mlx_dir / "train.jsonl", max_train)
    n_val = _copy_messages(val_src, mlx_dir / "valid.jsonl", max_val)
    return n_train, n_val


def main() -> None:
    parser = argparse.ArgumentParser(description="Train Jeju dialect LoRA locally with MLX.")
    parser.add_argument("--model", default="mlx-community/Qwen3-0.6B-4bit")
    parser.add_argument("--train-file", type=Path, default=Path("data/processed/train.jsonl"))
    parser.add_argument("--val-file", type=Path, default=Path("data/processed/val.jsonl"))
    parser.add_argument("--mlx-data-dir", type=Path, default=Path("data/mlx"))
    parser.add_argument("--adapter-path", type=Path, default=Path("outputs/mlx-qwen3-0.6b-jeju-lora"))
    parser.add_argument("--max-train", type=int, default=20000)
    parser.add_argument("--max-val", type=int, default=500)
    parser.add_argument("--iters", type=int, default=800)
    parser.add_argument("--batch-size", type=int, default=4)
    parser.add_argument("--num-layers", type=int, default=16)
    parser.add_argument("--lr", type=float, default=1e-4)
    parser.add_argument("--steps-per-eval", type=int, default=200)
    parser.add_argument("--save-every", type=int, default=200)
    parser.add_argument("--max-seq-length", type=int, default=256)
    args = parser.parse_args()

    n_tr, n_va = prepare_mlx_data(
        args.train_file,
        args.val_file,
        args.mlx_data_dir,
        max_train=args.max_train,
        max_val=args.max_val,
    )
    print(f"Prepared MLX dataset: train={n_tr}, valid={n_va} in {args.mlx_data_dir}")

    args.adapter_path.mkdir(parents=True, exist_ok=True)
    cmd = [
        sys.executable,
        "-m",
        "mlx_lm",
        "lora",
        "--model",
        args.model,
        "--train",
        "--data",
        str(args.mlx_data_dir),
        "--adapter-path",
        str(args.adapter_path),
        "--iters",
        str(args.iters),
        "--batch-size",
        str(args.batch_size),
        "--num-layers",
        str(args.num_layers),
        "--learning-rate",
        str(args.lr),
        "--steps-per-eval",
        str(args.steps_per_eval),
        "--save-every",
        str(args.save_every),
        "--max-seq-length",
        str(args.max_seq_length),
        "--mask-prompt",
    ]
    print("Running:", " ".join(cmd))
    subprocess.run(cmd, check=True)


if __name__ == "__main__":
    main()
