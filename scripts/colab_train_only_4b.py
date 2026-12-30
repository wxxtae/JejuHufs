"""Resume Qwen3-4B QLoRA training (1500 -> 2906) and immediately archive final_adapter."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def main() -> None:
    out_root = Path("/content/outputs/qwen3-4b-jeju-lora")
    out_root.mkdir(parents=True, exist_ok=True)
    subprocess.run(["tar", "-xzf", "/content/ckpt1500.tar.gz", "-C", str(out_root)], check=True)

    train_cmd = [
        sys.executable,
        "-m",
        "jejuhufs.train.train_qlora",
        "--base-model",
        "Qwen/Qwen3-4B",
        "--train-file",
        "/content/JejuHufs/data/processed/train.jsonl",
        "--val-file",
        "/content/JejuHufs/data/processed/val.jsonl",
        "--output-dir",
        str(out_root),
        "--lora-r",
        "32",
        "--lora-alpha",
        "64",
        "--batch-size",
        "4",
        "--grad-accum",
        "8",
        "--epochs",
        "1.0",
        "--save-steps",
        "700",
        "--eval-steps",
        "99999",
        "--resume",
    ]
    print("=== STARTING RESUME TRAINING (TRAIN-ONLY, NO BENCHMARK) ===")
    proc = subprocess.Popen(
        train_cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
    )
    assert proc.stdout is not None
    for line in proc.stdout:
        if any(k in line for k in ("loss", "100%", "Error", "Traceback", "Resuming", "checkpoint-")):
            print(line, end="", flush=True)
    rc = proc.wait()
    print("TRAIN_RC:", rc)
    if rc != 0:
        sys.exit(rc)

    archive_path = Path("/content/final_adapter_4b.tar.gz")
    subprocess.run(
        ["tar", "-czf", str(archive_path), "-C", str(out_root), "final_adapter"],
        check=True,
    )
    print(f"ARCHIVED: {archive_path} ({archive_path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
