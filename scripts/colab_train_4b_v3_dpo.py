"""Stage-3 On-Policy Self-Correction DPO (RL) for Qwen3-4B v2 -> v3-DPO on Colab T4.

1. Loads wxxtae/jejuhufs-qwen3-4b-lora-v2 via Unsloth.
2. Generates on-policy translations on 1,800+ Hard/60+ train-only Jeju sentences (0% test leakage).
3. Scores outputs with sentence-level chrF++ + copy/length penalties to mine hard negative pairs:
   (prompt, chosen=gold_standard, rejected=on_policy_model_error).
4. Runs TRL DPOTrainer (beta=0.1, lr=5e-6, rpo_alpha=0.5 if supported) for 1 epoch.
5. Archives final_adapter immediately for download.
"""

from __future__ import annotations

import inspect
import json
import sys
import subprocess
from pathlib import Path

import sacrebleu
import torch
from datasets import Dataset
from unsloth import FastLanguageModel, PatchDPOTrainer  # must import before trl
from trl import DPOConfig, DPOTrainer


def score_translation(pred: str, ref: str, dialect: str) -> float:
    pred = pred.strip()
    if not pred:
        return -50.0
    score = float(sacrebleu.sentence_chrf(pred, [ref], word_order=2).score)
    if pred == dialect and dialect != ref:
        score -= 15.0  # under-translation penalty
    ratio = len(pred) / max(len(ref), 1)
    if ratio > 1.6 or ratio < 0.5:
        score -= 10.0  # hallucination / truncation penalty
    return score


def main() -> None:
    PatchDPOTrainer()

    seed_path = Path("/content/JejuHufs/data/processed/dpo_seed_2000.jsonl")
    out_root = Path("/content/outputs/qwen3-4b-jeju-dpo-v3")
    out_root.mkdir(parents=True, exist_ok=True)

    rows = [json.loads(line) for line in seed_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    print(f"=== LOADED {len(rows)} DPO SEED PROMPTS ===", flush=True)

    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name="wxxtae/jejuhufs-qwen3-4b-lora-v2",
        max_seq_length=512,
        dtype=None,
        load_in_4bit=True,
    )
    tokenizer.padding_side = "left"
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    # Phase 1: On-policy candidate generation to mine real model errors
    FastLanguageModel.for_inference(model)
    prompts = []
    for r in rows:
        msgs = r["messages"][:2]  # system + user
        p = tokenizer.apply_chat_template(
            msgs, tokenize=False, add_generation_prompt=True, enable_thinking=False
        )
        prompts.append(p)

    dpo_pairs: list[dict[str, str]] = []
    batch_size = 16
    print("=== PHASE 1: ON-POLICY ERROR MINING (TEMP=0.8, 2 SAMPLES/PROMPT) ===", flush=True)
    for start in range(0, len(rows), batch_size):
        batch_rows = rows[start : start + batch_size]
        batch_prompts = prompts[start : start + batch_size]
        enc = tokenizer(
            batch_prompts,
            return_tensors="pt",
            padding=True,
            truncation=True,
            max_length=384,
        ).to(model.device)
        in_len = enc["input_ids"].shape[1]

        # Generate 2 diverse samples per prompt
        cands_per_row: list[list[str]] = [[] for _ in batch_rows]
        for _ in range(2):
            with torch.inference_mode():
                gen = model.generate(
                    **enc,
                    max_new_tokens=140,
                    do_sample=True,
                    temperature=0.8,
                    top_p=0.9,
                    pad_token_id=tokenizer.pad_token_id,
                )
            decoded = tokenizer.batch_decode(gen[:, in_len:], skip_special_tokens=True)
            for idx, txt in enumerate(decoded):
                clean = txt.strip().splitlines()[0].strip() if txt.strip() else ""
                cands_per_row[idx].append(clean)

        for r, prompt_str, cands in zip(batch_rows, batch_prompts, cands_per_row):
            dialect = r["dialect"]
            ref = r["standard"]
            scored = [(score_translation(c, ref, dialect), c) for c in cands if c and c != ref]
            if not scored:
                continue
            scored.sort(key=lambda x: x[0])
            worst_score, worst_pred = scored[0]
            # Mine genuine errors (margin >= 6.0 chrF++ below gold 100.0)
            if worst_score <= 94.0:
                dpo_pairs.append(
                    {
                        "prompt": prompt_str,
                        "chosen": ref + tokenizer.eos_token,
                        "rejected": worst_pred + tokenizer.eos_token,
                    }
                )

        if (start // batch_size) % 20 == 0:
            print(
                f"  mined {start + len(batch_rows)}/{len(rows)} -> {len(dpo_pairs)} preference pairs",
                flush=True,
            )

    print(f"=== TOTAL MINED DPO PAIRS: {len(dpo_pairs)} ===", flush=True)
    if len(dpo_pairs) < 50:
        print("Not enough DPO pairs mined; exiting.", flush=True)
        sys.exit(1)

    # Save mined pairs for reproducibility
    pairs_path = out_root / "dpo_pairs.jsonl"
    pairs_path.write_text(
        "\n".join(json.dumps(p, ensure_ascii=False) for p in dpo_pairs) + "\n",
        encoding="utf-8",
    )

    # Phase 2: DPO Training
    print("=== PHASE 2: DPO TRAINING (BETA=0.1, LR=5E-6, 1 EPOCH) ===", flush=True)
    FastLanguageModel.for_training(model, use_gradient_checkpointing="unsloth")
    for name, param in model.named_parameters():
        if "lora_" in name:
            param.requires_grad = True

    ds = Dataset.from_list(dpo_pairs)
    cfg_params = inspect.signature(DPOConfig.__init__).parameters
    cfg_kwargs: dict = {
        "per_device_train_batch_size": 2,
        "gradient_accumulation_steps": 8,
        "warmup_ratio": 0.05,
        "num_train_epochs": 1.0,
        "learning_rate": 5e-6,
        "fp16": True,
        "bf16": False,
        "logging_steps": 10,
        "save_strategy": "no",
        "optim": "adamw_8bit",
        "lr_scheduler_type": "cosine",
        "beta": 0.1,
        "max_length": 512,
        "max_prompt_length": 320,
        "output_dir": str(out_root),
        "report_to": "none",
    }
    if "rpo_alpha" in cfg_params:
        cfg_kwargs["rpo_alpha"] = 0.5  # prevents SFT calibration drift in translation DPO

    trainer_params = inspect.signature(DPOTrainer.__init__).parameters
    tok_key = "processing_class" if "processing_class" in trainer_params else "tokenizer"
    trainer = DPOTrainer(
        model=model,
        ref_model=None,
        args=DPOConfig(**cfg_kwargs),
        train_dataset=ds,
        **{tok_key: tokenizer},
    )
    trainer.train()

    final_dir = out_root / "final_adapter"
    model.save_pretrained(str(final_dir))
    tokenizer.save_pretrained(str(final_dir))

    archive_path = Path("/content/final_adapter_4b_v3_dpo.tar.gz")
    subprocess.run(
        ["tar", "-czf", str(archive_path), "-C", str(out_root), "final_adapter"],
        check=True,
    )
    print(f"ARCHIVED: {archive_path} ({archive_path.stat().st_size} bytes)", flush=True)


if __name__ == "__main__":
    main()
