"""Train Qwen3-0.6B v2 (elderly/hard boosted + lexicon internalized) on Colab T4 and archive adapter."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def main() -> None:
    out_root = Path("/content/outputs/qwen3-0.6b-jeju-lora-v2")
    out_root.mkdir(parents=True, exist_ok=True)

    train_cmd = [
        sys.executable,
        "-m",
        "jejuhufs.train.train_qlora",
        "--base-model",
        "Qwen/Qwen3-0.6B",
        "--train-file",
        "/content/JejuHufs/data/processed/train_v2.jsonl",
        "--val-file",
        "/content/JejuHufs/data/processed/val.jsonl",
        "--output-dir",
        str(out_root),
        "--lora-r",
        "32",
        "--lora-alpha",
        "64",
        "--batch-size",
        "16",
        "--grad-accum",
        "2",
        "--epochs",
        "1.0",
        "--save-steps",
        "1000",
        "--eval-steps",
        "1000",
    ]
    print("=== STARTING QWEN3-0.6B V2 TRAINING ===")
    proc = subprocess.Popen(
        train_cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
    )
    assert proc.stdout is not None
    for line in proc.stdout:
        if any(k in line for k in ("loss", "eval_", "100%", "Error", "Traceback", "checkpoint-")):
            print(line, end="", flush=True)
    rc = proc.wait()
    print("TRAIN_RC:", rc)
    if rc != 0:
        sys.exit(rc)

    archive_path = Path("/content/final_adapter_06b_v2.tar.gz")
    subprocess.run(
        ["tar", "-czf", str(archive_path), "-C", str(out_root), "final_adapter"],
        check=True,
    )
    print(f"ARCHIVED: {archive_path} ({archive_path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
