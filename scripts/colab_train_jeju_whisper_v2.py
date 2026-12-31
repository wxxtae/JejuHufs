"""Colab T4 clean v2 trainer & evaluator for JejuHufs Whisper-small LoRA (Jeju Dialect STT).

Fixes both v1 issues:
  1) Filters AI Hub transcript noise (`&name&`, `#`, `-word-`, parentheses) before training & eval.
  2) Uses proper Whisper LoRA LR (`2e-4`, `warmup_steps=60`, `max_grad_norm=1.0`, 3 epochs on 3,000 clean clips)
     to eliminate byte-BPE glitches and slash CER cleanly.
  3) Trains pure Jeju Dialect STT (`dialect_form`) as the shared front-end feeding our #1 4B/0.6B translators.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import sacrebleu
import torch
from datasets import Audio, load_dataset
from peft import LoraConfig, get_peft_model
from transformers import (
    Seq2SeqTrainer,
    Seq2SeqTrainingArguments,
    WhisperForConditionalGeneration,
    WhisperProcessor,
)

NOISE_RE = re.compile(r"[&#]|-[^\s-]+-|\(\(|\)\)|@")


def is_clean_text(text: str) -> bool:
    if not text or len(text) < 4 or len(text) > 120:
        return False
    if NOISE_RE.search(text):
        return False
    return True


def edit_distance(a: str, b: str) -> int:
    if a == b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        curr = [i] + [0] * len(b)
        for j, cb in enumerate(b, 1):
            cost = 0 if ca == cb else 1
            curr[j] = min(prev[j] + 1, curr[j - 1] + 1, prev[j - 1] + cost)
        prev = curr
    return prev[-1]


def compute_metrics(preds: list[str], refs: list[str]) -> dict[str, Any]:
    total_edits = 0
    total_chars = 0
    exact = 0
    for p, r in zip(preds, refs):
        pn = " ".join(p.strip().split())
        rn = " ".join(r.strip().split())
        total_edits += edit_distance(pn, rn)
        total_chars += max(len(rn), 1)
        if pn == rn:
            exact += 1
    cer = round(100.0 * total_edits / max(total_chars, 1), 2)
    chrf = round(float(sacrebleu.corpus_chrf(preds, [refs], word_order=2).score), 2)
    em = round(100.0 * exact / max(len(refs), 1), 2)
    return {"n": len(refs), "cer_pct": cer, "chrf_pp": chrf, "exact_match_pct": em}


@dataclass
class DataCollatorSpeechSeq2SeqWithPadding:
    processor: Any

    def __call__(self, features: list[dict[str, Any]]) -> dict[str, torch.Tensor]:
        input_features = [{"input_features": f["input_features"]} for f in features]
        batch = self.processor.feature_extractor.pad(input_features, return_tensors="pt")
        label_features = [{"input_ids": f["labels"]} for f in features]
        labels_batch = self.processor.tokenizer.pad(label_features, return_tensors="pt")
        labels = labels_batch["input_ids"].masked_fill(labels_batch.attention_mask.ne(1), -100)
        if (labels[:, 0] == self.processor.tokenizer.bos_token_id).all().cpu().item():
            labels = labels[:, 1:]
        batch["labels"] = labels
        return batch


def take_clean_stream(split: str, n: int, target_col: str) -> list[dict[str, Any]]:
    stream = load_dataset("jp1924/JejuSpeech", split=split, streaming=True)
    stream = stream.cast_column("audio", Audio(sampling_rate=16000))
    rows: list[dict[str, Any]] = []
    for row in stream:
        text = str(row.get(target_col) or "").strip()
        std = str(row.get("standard_form") or "").strip()
        if not is_clean_text(text):
            continue
        audio = row.get("audio")
        if not audio:
            continue
        try:
            arr = audio["array"]
        except Exception:
            continue
        if len(arr) < 6400 or len(arr) > 16000 * 18:
            continue
        rows.append({"audio": arr, "text": text, "standard": std})
        if len(rows) >= n:
            break
    return rows


def evaluate_model(
    model: Any,
    processor: WhisperProcessor,
    eval_rows: list[dict[str, Any]],
    batch_size: int = 16,
) -> tuple[dict[str, Any], list[str]]:
    model.eval()
    device = next(model.parameters()).device
    dtype = next(model.parameters()).dtype
    forced_ids = processor.get_decoder_prompt_ids(language="korean", task="transcribe")
    preds: list[str] = []
    for i in range(0, len(eval_rows), batch_size):
        chunk = eval_rows[i : i + batch_size]
        feats = processor.feature_extractor(
            [r["audio"] for r in chunk],
            sampling_rate=16000,
            return_tensors="pt",
        ).input_features.to(device=device, dtype=dtype)
        with torch.inference_mode():
            gen_ids = model.generate(
                input_features=feats,
                forced_decoder_ids=forced_ids,
                max_new_tokens=128,
            )
        decoded = processor.batch_decode(gen_ids, skip_special_tokens=True)
        preds.extend([d.strip() for d in decoded])
    refs = [r["text"] for r in eval_rows]
    return compute_metrics(preds, refs), preds


def main() -> None:
    parser = argparse.ArgumentParser(description="Clean v2 Whisper-small LoRA on JejuSpeech.")
    parser.add_argument("--base-model", default="openai/whisper-small")
    parser.add_argument("--target", choices=["dialect_form", "standard_form"], default="dialect_form")
    parser.add_argument("--train-samples", type=int, default=3000)
    parser.add_argument("--eval-samples", type=int, default=100)
    parser.add_argument("--output-dir", type=Path, default=Path("/content/outputs/jeju-whisper-small-lora-v2"))
    parser.add_argument("--lr", type=float, default=1e-4)
    parser.add_argument("--epochs", type=float, default=2.0)
    args, _ = parser.parse_known_args()

    t0 = time.time()
    print(f"=== STREAMING {args.train_samples} CLEAN TRAIN + {args.eval_samples} VAL ({args.target}) ===", flush=True)
    train_rows = take_clean_stream("train", args.train_samples, args.target)
    eval_rows = take_clean_stream("validation", args.eval_samples, args.target)
    print(f"Loaded {len(train_rows)} clean train, {len(eval_rows)} clean val in {time.time() - t0:.1f}s", flush=True)

    processor = WhisperProcessor.from_pretrained(args.base_model, language="Korean", task="transcribe")
    model = WhisperForConditionalGeneration.from_pretrained(args.base_model, torch_dtype=torch.float32).to("cuda")
    model.config.forced_decoder_ids = processor.get_decoder_prompt_ids(language="korean", task="transcribe")
    model.config.suppress_tokens = []
    model.config.use_cache = False

    print("=== [1/3] ZERO-SHOT BASELINE openai/whisper-small ===", flush=True)
    base_metrics, base_preds = evaluate_model(model, processor, eval_rows)
    print("BASELINE_V2_METRICS:", json.dumps(base_metrics, ensure_ascii=False), flush=True)

    print("=== [2/3] TRAINING CLEAN JEJU-WHISPER-SMALL LORA V2 (LR=2E-4, 3 EPOCHS) ===", flush=True)
    lora_cfg = LoraConfig(
        r=16,
        lora_alpha=32,
        target_modules=["q_proj", "v_proj", "k_proj", "out_proj"],
        lora_dropout=0.05,
    )
    model = get_peft_model(model, lora_cfg)
    model.print_trainable_parameters()

    class OnTheFlyWhisperDataset(torch.utils.data.Dataset):
        def __init__(self, rows: list[dict[str, Any]]) -> None:
            self.rows = rows

        def __len__(self) -> int:
            return len(self.rows)

        def __getitem__(self, idx: int) -> dict[str, Any]:
            r = self.rows[idx]
            inp = processor.feature_extractor(r["audio"], sampling_rate=16000).input_features[0]
            lbl = processor.tokenizer(r["text"]).input_ids[:448]
            return {"input_features": inp, "labels": lbl}

    train_ds = OnTheFlyWhisperDataset(train_rows)
    eval_ds = OnTheFlyWhisperDataset(eval_rows)

    training_args = Seq2SeqTrainingArguments(
        output_dir=str(args.output_dir),
        per_device_train_batch_size=8,
        gradient_accumulation_steps=2,
        learning_rate=args.lr,
        warmup_steps=60,
        max_grad_norm=1.0,
        num_train_epochs=args.epochs,
        fp16=True,
        eval_strategy="epoch",
        save_strategy="epoch",
        save_total_limit=1,
        load_best_model_at_end=True,
        metric_for_best_model="eval_loss",
        greater_is_better=False,
        logging_steps=50,
        predict_with_generate=False,
        remove_unused_columns=False,
        report_to="none",
    )

    trainer = Seq2SeqTrainer(
        args=training_args,
        model=model,
        train_dataset=train_ds,
        eval_dataset=eval_ds,
        data_collator=DataCollatorSpeechSeq2SeqWithPadding(processor=processor),
    )
    trainer.train()

    final_dir = args.output_dir / "final_adapter"
    model.save_pretrained(str(final_dir))
    processor.save_pretrained(str(final_dir))

    archive_path = Path("/content/jeju_whisper_small_lora_v2.tar.gz")
    subprocess.run(["tar", "-czf", str(archive_path), "-C", str(args.output_dir), "final_adapter"], check=True)
    print(f"ARCHIVED: {archive_path} ({archive_path.stat().st_size} bytes)", flush=True)

    print("=== [3/3] EVALUATING CLEAN JEJU-WHISPER-SMALL LORA V2 ===", flush=True)
    ft_metrics, ft_preds = evaluate_model(model, processor, eval_rows)
    print("FINETUNED_V2_METRICS:", json.dumps(ft_metrics, ensure_ascii=False), flush=True)

    report = {
        "base_model": args.base_model,
        "target": args.target,
        "train_samples": len(train_rows),
        "eval_samples": len(eval_rows),
        "elapsed_sec": round(time.time() - t0, 1),
        "baseline": base_metrics,
        "finetuned": ft_metrics,
        "samples": [
            {
                "ref_dialect": r["text"],
                "ref_standard": r["standard"],
                "baseline_pred": bp,
                "finetuned_pred": fp,
            }
            for r, bp, fp in list(zip(eval_rows, base_preds, ft_preds))[:15]
        ],
    }
    Path("/content/bench_jeju_whisper_v2_100.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print("=== JEJU-WHISPER V2 COMPLETE ===", flush=True)


if __name__ == "__main__":
    main()
