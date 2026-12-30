"""Colab T4 (15GB VRAM) Unsloth 4-bit QLoRA trainer for ultra-lightweight Jeju models.

Targets Qwen/Qwen3-0.6B (~400MB Q4 GGUF) or Qwen/Qwen3-1.7B (~1.0GB Q4 GGUF)
for on-device / mobile deployment, with automatic checkpoint resume for free Colab quotas.
"""

from __future__ import annotations

import argparse
from pathlib import Path


def find_latest_checkpoint(output_dir: Path) -> str | None:
    if not output_dir.exists():
        return None
    ckpts = sorted(
        (p for p in output_dir.iterdir() if p.is_dir() and p.name.startswith("checkpoint-")),
        key=lambda p: int(p.name.split("-")[-1]),
    )
    return str(ckpts[-1]) if ckpts else None


def main() -> None:
    parser = argparse.ArgumentParser(description="Train ultra-lightweight Jeju dialect QLoRA on Colab T4.")
    parser.add_argument("--base-model", default="Qwen/Qwen3-1.7B", help="e.g. Qwen/Qwen3-0.6B or Qwen/Qwen3-1.7B")
    parser.add_argument("--train-file", type=Path, default=Path("data/processed/train.jsonl"))
    parser.add_argument("--val-file", type=Path, default=Path("data/processed/val.jsonl"))
    parser.add_argument("--output-dir", type=Path, default=Path("outputs/qwen3-1.7b-jeju-lora"))
    parser.add_argument("--max-seq-len", type=int, default=512)
    parser.add_argument("--lora-r", type=int, default=32)
    parser.add_argument("--lora-alpha", type=int, default=64)
    parser.add_argument("--batch-size", type=int, default=8)
    parser.add_argument("--grad-accum", type=int, default=4)
    parser.add_argument("--lr", type=float, default=2e-4)
    parser.add_argument("--epochs", type=float, default=2.0)
    parser.add_argument("--save-steps", type=int, default=500)
    parser.add_argument("--eval-steps", type=int, default=500)
    parser.add_argument("--resume", action="store_true", help="Auto-resume from latest checkpoint in output-dir.")
    parser.add_argument("--init-adapter", default=None, help="Existing PEFT adapter dir/repo for Stage-2 continual LoRA.")
    parser.add_argument("--push-to-hub", default=None, help="Optional HF repo ID to upload adapter.")
    parser.add_argument("--export-gguf", default=None, help="Optional GGUF quant method, e.g. q4_k_m.")
    args = parser.parse_args()

    import inspect

    from unsloth import FastLanguageModel  # must be imported before trl/transformers/peft
    from datasets import load_dataset
    from trl import SFTConfig, SFTTrainer

    if args.init_adapter:
        model, tokenizer = FastLanguageModel.from_pretrained(
            model_name=args.init_adapter,
            max_seq_length=args.max_seq_len,
            dtype=None,
            load_in_4bit=True,
        )
        FastLanguageModel.for_training(model, use_gradient_checkpointing="unsloth")
        for name, param in model.named_parameters():
            if "lora_" in name:
                param.requires_grad = True
    else:
        model, tokenizer = FastLanguageModel.from_pretrained(
            model_name=args.base_model,
            max_seq_length=args.max_seq_len,
            dtype=None,
            load_in_4bit=True,
        )
        model = FastLanguageModel.get_peft_model(
            model,
            r=args.lora_r,
            target_modules=[
                "q_proj",
                "k_proj",
                "v_proj",
                "o_proj",
                "gate_proj",
                "up_proj",
                "down_proj",
            ],
            lora_alpha=args.lora_alpha,
            lora_dropout=0.0,
            bias="none",
            use_gradient_checkpointing="unsloth",
            random_state=42,
        )

    def format_chat(batch: dict) -> dict:
        texts = [
            tokenizer.apply_chat_template(
                msgs,
                tokenize=False,
                add_generation_prompt=False,
                enable_thinking=False,
            )
            for msgs in batch["messages"]
        ]
        return {"text": texts}

    train_ds = load_dataset("json", data_files=str(args.train_file), split="train").map(
        format_chat, batched=True
    )
    val_ds = load_dataset("json", data_files=str(args.val_file), split="train").map(
        format_chat, batched=True
    )

    cfg_params = inspect.signature(SFTConfig.__init__).parameters
    cfg_kwargs: dict = {
        "dataset_text_field": "text",
        "per_device_train_batch_size": args.batch_size,
        "per_device_eval_batch_size": args.batch_size,
        "gradient_accumulation_steps": args.grad_accum,
        "warmup_ratio": 0.03,
        "num_train_epochs": args.epochs,
        "learning_rate": args.lr,
        "fp16": True,
        "bf16": False,
        "logging_steps": 50,
        "eval_strategy": "steps",
        "eval_steps": args.eval_steps,
        "save_strategy": "steps",
        "save_steps": args.save_steps,
        "save_total_limit": 3,
        "optim": "adamw_8bit",
        "lr_scheduler_type": "cosine",
        "output_dir": str(args.output_dir),
        "report_to": "none",
    }
    if "max_length" in cfg_params:
        cfg_kwargs["max_length"] = args.max_seq_len
    elif "max_seq_length" in cfg_params:
        cfg_kwargs["max_seq_length"] = args.max_seq_len

    trainer_params = inspect.signature(SFTTrainer.__init__).parameters
    tok_key = "processing_class" if "processing_class" in trainer_params else "tokenizer"
    trainer = SFTTrainer(
        model=model,
        train_dataset=train_ds,
        eval_dataset=val_ds,
        args=SFTConfig(**cfg_kwargs),
        **{tok_key: tokenizer},
    )

    ckpt = find_latest_checkpoint(args.output_dir) if args.resume else None
    trainer.train(resume_from_checkpoint=ckpt)

    final_dir = args.output_dir / "final_adapter"
    model.save_pretrained(str(final_dir))
    tokenizer.save_pretrained(str(final_dir))

    if args.push_to_hub:
        model.push_to_hub(args.push_to_hub)
        tokenizer.push_to_hub(args.push_to_hub)

    if args.export_gguf:
        gguf_dir = args.output_dir / f"gguf_{args.export_gguf}"
        model.save_pretrained_gguf(str(gguf_dir), tokenizer, quantization_method=args.export_gguf)


if __name__ == "__main__":
    main()
