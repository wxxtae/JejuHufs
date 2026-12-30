"""Stage-3 Jeju Food/Halal Domain Continual LoRA for BOTH Track A (0.6B) and Track B (4B) on Colab T4.

Trains both models on the exact same anti-forgetting mix (2,000 general replay + 3x 403 food domain pairs),
benchmarks BOTH on:
  1) 40 unseen held-out food/halal merchant utterances (NO pre_guards)
  2) 200 sealed general Jeju test utterances (anti-regression check)
and archives both final_adapters immediately.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def run(cmd: list[str], label: str) -> None:
    print(f"\n=== {label} ===", flush=True)
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
    assert proc.stdout is not None
    for line in proc.stdout:
        if any(k in line for k in ("loss", "100%", "Error", "Traceback", "chrf_pp", "cer_pct", "exact_match", "sacrebleu_bleu")):
            print(line, end="", flush=True)
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"{label} failed with rc={rc}")


def main() -> None:
    train_file = "/content/JejuHufs/data/processed/train_stage3_food_mlx/train.jsonl"
    val_file = "/content/JejuHufs/data/processed/val.jsonl"
    food_test = "/content/JejuHufs/data/food_domain/food_test_heldout.jsonl"
    sealed_test = "/content/JejuHufs/data/processed/test_sealed.jsonl"

    jobs = [
        {
            "name": "06b_v2_1_food",
            "base": "Qwen/Qwen3-0.6B",
            "init": "wxxtae/jejuhufs-qwen3-0.6b-lora-v2",
            "out": "/content/outputs/qwen3-0.6b-jeju-lora-v2_1-food",
            "archive": "/content/final_adapter_06b_v2_1_food.tar.gz",
            "bs": "8",
            "ga": "4",
            "lr": "4e-5",
            "eval_bs": "8",
        },
        {
            "name": "4b_v2_1_food",
            "base": "Qwen/Qwen3-4B",
            "init": "wxxtae/jejuhufs-qwen3-4b-lora-v2",
            "out": "/content/outputs/qwen3-4b-jeju-lora-v2_1-food",
            "archive": "/content/final_adapter_4b_v2_1_food.tar.gz",
            "bs": "4",
            "ga": "8",
            "lr": "3e-5",
            "eval_bs": "4",
        },
    ]

    for j in jobs:
        out_dir = Path(j["out"])
        out_dir.mkdir(parents=True, exist_ok=True)
        run(
            [
                sys.executable,
                "-m",
                "jejuhufs.train.train_qlora",
                "--base-model", j["base"],
                "--init-adapter", j["init"],
                "--train-file", train_file,
                "--val-file", val_file,
                "--output-dir", j["out"],
                "--batch-size", j["bs"],
                "--grad-accum", j["ga"],
                "--lr", j["lr"],
                "--epochs", "1.0",
                "--save-steps", "99999",
                "--eval-steps", "99999",
            ],
            f"TRAIN {j['name']}",
        )
        subprocess.run(["tar", "-czf", j["archive"], "-C", j["out"], "final_adapter"], check=True)
        print(f"ARCHIVED: {j['archive']} ({Path(j['archive']).stat().st_size} bytes)", flush=True)

        adapter_path = str(out_dir / "final_adapter")
        run(
            [
                sys.executable,
                "-m",
                "jejuhufs.eval.benchmark",
                "--test-file", food_test,
                "--model-id", j["base"],
                "--model-type", "qwen_chat",
                "--adapter-path", adapter_path,
                "--batch-size", j["eval_bs"],
                "--out-json", f"/content/bench_food_{j['name']}.json",
                "--save-predictions", f"/content/preds_food_{j['name']}.jsonl",
            ],
            f"BENCH FOOD 40 {j['name']}",
        )
        run(
            [
                sys.executable,
                "-m",
                "jejuhufs.eval.benchmark",
                "--test-file", sealed_test,
                "--limit", "200",
                "--model-id", j["base"],
                "--model-type", "qwen_chat",
                "--adapter-path", adapter_path,
                "--batch-size", j["eval_bs"],
                "--out-json", f"/content/bench_sealed200_{j['name']}.json",
                "--save-predictions", f"/content/preds_sealed200_{j['name']}.jsonl",
            ],
            f"BENCH SEALED 200 {j['name']}",
        )

    print("\n=== ALL STAGE-3 BOTH MODELS COMPLETE ===", flush=True)


if __name__ == "__main__":
    main()
