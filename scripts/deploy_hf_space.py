"""Upload JejuHufs Qwen3-0.6B LoRA inference server to Hugging Face Spaces (Free CPU Basic, $0).

Prerequisites:
    .venv/bin/python -c "from huggingface_hub import login; login()"

Usage:
    .venv/bin/python scripts/deploy_hf_space.py --space-name jejuhufs-jeju-slm
"""

from __future__ import annotations

import argparse
import shutil
import tempfile
from pathlib import Path

from huggingface_hub import HfApi


def main() -> None:
    parser = argparse.ArgumentParser(description="Deploy Qwen3-0.6B Jeju LoRA to HF Free CPU Space")
    parser.add_argument("--space-name", default="jejuhufs-jeju-slm")
    parser.add_argument("--private", action="store_true", help="Create private Space (public recommended for Vercel)")
    parser.add_argument(
        "--adapter-dir",
        default="outputs/qwen3-0.6b-jeju-lora-v2_1-food/final_adapter",
        help="Path to PEFT LoRA adapter directory",
    )
    args = parser.parse_args()

    root = Path(__file__).resolve().parents[1]
    hf_space_dir = root / "hf_space"
    adapter_src = (root / args.adapter_dir).resolve()
    if not adapter_src.exists():
        raise FileNotFoundError(f"Adapter directory not found: {adapter_src}")

    api = HfApi()
    user = api.whoami()["name"]
    repo_id = f"{user}/{args.space_name}"
    print(f"Target HF Space (Free CPU Basic): https://huggingface.co/spaces/{repo_id}")

    api.create_repo(
        repo_id=repo_id,
        repo_type="space",
        space_sdk="docker",
        space_hardware="cpu-basic",
        private=args.private,
        exist_ok=True,
    )

    with tempfile.TemporaryDirectory() as tmp:
        stage = Path(tmp) / "space"
        shutil.copytree(hf_space_dir, stage)
        shutil.copytree(adapter_src, stage / "adapter", dirs_exist_ok=True)
        api.upload_folder(
            folder_path=str(stage),
            repo_id=repo_id,
            repo_type="space",
            commit_message="Deploy JejuHufs Qwen3-0.6B LoRA v2.1-food inference API",
        )

    space_url = f"https://{user.lower()}-{args.space_name.lower()}.hf.space"
    print(f"Uploaded! Space API URL: {space_url}/translate")
    print("Next: set JEJU_MODEL_API_URL in Vercel and redeploy:")
    print(f"  printf '%s' '{space_url}/translate' | vercel env add JEJU_MODEL_API_URL production")
    print("  vercel --prod --yes")


if __name__ == "__main__":
    main()
