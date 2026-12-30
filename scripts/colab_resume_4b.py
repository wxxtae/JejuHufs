"""Resume Qwen3-4B QLoRA training from checkpoint-1500 and run sealed benchmarks on Colab T4."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def main() -> None:
    out_root = Path("/content/outputs/qwen3-4b-jeju-lora")
    out_root.mkdir(parents=True, exist_ok=True)
    subprocess.run(["tar", "-xzf", "/content/ckpt1500.tar.gz", "-C", str(out_root)], check=True)
    print("Extracted checkpoint-1500:", sorted(p.name for p in (out_root / "checkpoint-1500").iterdir()))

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
        "500",
        "--eval-steps",
        "500",
        "--resume",
    ]
    print("=== STARTING RESUME TRAINING ===")
    with open("/content/train_4b.log", "w", encoding="utf-8") as logf:
        proc = subprocess.Popen(
            train_cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
        )
        assert proc.stdout is not None
        for line in proc.stdout:
            logf.write(line)
            logf.flush()
            if any(k in line for k in ("loss", "eval_", "100%", "Error", "Traceback", "Resuming", "checkpoint-")):
                print(line, end="", flush=True)
        rc = proc.wait()
    print("TRAIN_RC:", rc)
    if rc != 0:
        sys.exit(rc)

    for limit, out_name in [
        ("200", "bench_qwen3_4b_colab_lora_200.json"),
        (None, "bench_qwen3_4b_colab_lora_1000.json"),
    ]:
        print(f"=== RUNNING BENCHMARK ({out_name}) ===")
        cmd = [
            sys.executable,
            "-m",
            "jejuhufs.eval.benchmark",
            "--test-file",
            "/content/JejuHufs/data/processed/test_sealed.jsonl",
            "--model-id",
            "Qwen/Qwen3-4B",
            "--adapter-path",
            str(out_root / "final_adapter"),
            "--model-type",
            "qwen_chat",
            "--batch-size",
            "16",
            "--out-json",
            f"/content/outputs/{out_name}",
        ]
        if limit is not None:
            cmd.extend(["--limit", limit])
        subprocess.run(cmd, check=True)

    print("=== ALL DONE ===")


if __name__ == "__main__":
    main()
