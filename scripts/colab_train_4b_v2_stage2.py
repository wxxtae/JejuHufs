"""Stage-2 Data-Centric continual LoRA training for Qwen3-4B Pro (v1 -> v2) on Colab T4.

Loads existing 1st-place adapter from HF Hub (`wxxtae/jejuhufs-qwen3-4b-lora`) and
applies low-LR (5e-5) Stage-2 fine-tuning on 30,000 elderly/Hard/lexicon-boosted
records (~50 min on T4), then immediately archives final_adapter.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def main() -> None:
    out_root = Path("/content/outputs/qwen3-4b-jeju-lora-v2")
    out_root.mkdir(parents=True, exist_ok=True)

    train_cmd = [
        sys.executable,
        "-m",
        "jejuhufs.train.train_qlora",
        "--base-model",
        "Qwen/Qwen3-4B",
        "--init-adapter",
        "wxxtae/jejuhufs-qwen3-4b-lora",
        "--train-file",
        "/content/JejuHufs/data/processed/train_v2_stage2.jsonl",
        "--val-file",
        "/content/JejuHufs/data/processed/val.jsonl",
        "--output-dir",
        str(out_root),
        "--batch-size",
        "4",
        "--grad-accum",
        "8",
        "--lr",
        "5e-5",
        "--epochs",
        "1.0",
        "--save-steps",
        "500",
        "--eval-steps",
        "99999",
    ]
    print("=== STARTING QWEN3-4B V2 STAGE-2 CONTINUAL TRAINING ===")
    proc = subprocess.Popen(
        train_cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
    )
    assert proc.stdout is not None
    for line in proc.stdout:
        if any(k in line for k in ("loss", "100%", "Error", "Traceback", "checkpoint-")):
            print(line, end="", flush=True)
    rc = proc.wait()
    print("TRAIN_RC:", rc)
    if rc != 0:
        sys.exit(rc)

    archive_path = Path("/content/final_adapter_4b_v2.tar.gz")
    subprocess.run(
        ["tar", "-czf", str(archive_path), "-C", str(out_root), "final_adapter"],
        check=True,
    )
    print(f"ARCHIVED: {archive_path} ({archive_path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
