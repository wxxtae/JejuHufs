"""Upload JejuHufs Qwen3-4B Pro LoRA adapter (checkpoint-2000) to Hugging Face Model Hub ($0)."""

from __future__ import annotations

import argparse
from pathlib import Path

from huggingface_hub import HfApi


def main() -> None:
    parser = argparse.ArgumentParser(description="Upload Qwen3-4B Jeju LoRA adapter to HF Model Hub.")
    parser.add_argument("--repo-name", default="jejuhufs-qwen3-4b-lora")
    parser.add_argument(
        "--adapter-dir",
        type=Path,
        default=Path("outputs/qwen3-4b-jeju-lora/checkpoint-2000"),
    )
    args = parser.parse_args()

    if not args.adapter_dir.exists():
        raise FileNotFoundError(f"Adapter directory not found: {args.adapter_dir}")

    api = HfApi()
    user = api.whoami()["name"]
    repo_id = f"{user}/{args.repo_name}"
    print(f"Uploading {args.adapter_dir} -> https://huggingface.co/{repo_id}")

    api.create_repo(repo_id=repo_id, repo_type="model", private=False, exist_ok=True)
    api.upload_folder(
        folder_path=str(args.adapter_dir),
        repo_id=repo_id,
        repo_type="model",
        commit_message="Upload JejuHufs Qwen3-4B Pro LoRA (ckpt-2000, chrF++ 86.81 / Hard 77.67)",
    )
    print(f"Done: https://huggingface.co/{repo_id}")


if __name__ == "__main__":
    main()
