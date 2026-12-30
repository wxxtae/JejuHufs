"""Unified benchmark runner for Jeju -> Standard Korean translation models.

Supports:
- sbaru/jeju-satoru (KoBART Seq2Seq)
- postcn/Jeju-Standard_Korean_Translator (88M CausalLM with <d2s> prefix)
- Qwen/Qwen3-0.6B, Qwen/Qwen3-1.7B (zero-shot or with PEFT LoRA adapter)
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

from jejuhufs.data.build_lexicon import lookup_hints
from jejuhufs.data.prepare_dataset import SYSTEM_PROMPT_D2S
from jejuhufs.eval.metrics import evaluate_predictions


def load_test_set(path: Path, limit: int | None = None) -> list[dict]:
    rows: list[dict] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
            if limit and len(rows) >= limit:
                break
    return rows


def run_seq2seq_model(model_id: str, inputs: list[str], batch_size: int = 16) -> list[str]:
    import torch
    from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

    # BART beam/greedy generation on Apple MPS can stall; prefer CUDA or fast CPU for 124M Seq2Seq.
    device = "cuda" if torch.cuda.is_available() else "cpu"
    tokenizer = AutoTokenizer.from_pretrained(model_id)
    model = AutoModelForSeq2SeqLM.from_pretrained(model_id).to(device)
    model.eval()

    formatted = [f"[제주] {text}" if "jeju-satoru" in model_id else text for text in inputs]
    preds: list[str] = []
    for i in range(0, len(formatted), batch_size):
        batch = formatted[i : i + batch_size]
        enc = tokenizer(batch, return_tensors="pt", padding=True, truncation=True, max_length=192).to(device)
        with torch.no_grad():
            out = model.generate(**enc, max_new_tokens=128, num_beams=1)
        for p in tokenizer.batch_decode(out, skip_special_tokens=True):
            cleaned = p.strip()
            for prefix in ("[표준]", "[제주]"):
                if cleaned.startswith(prefix):
                    cleaned = cleaned[len(prefix) :].strip()
            preds.append(cleaned)
    return preds


def run_causal_model(
    model_id: str,
    inputs: list[str],
    *,
    adapter_path: str | None = None,
    mode: str = "qwen_chat",
    batch_size: int = 8,
) -> list[str]:
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    if torch.cuda.is_available():
        device = "cuda"
        dtype = torch.float16
    elif mode == "qwen_chat" and torch.backends.mps.is_available():
        device = "mps"
        dtype = torch.bfloat16
    else:
        device = "cpu"
        dtype = torch.float32
    tokenizer = AutoTokenizer.from_pretrained(model_id, padding_side="left")
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    model = AutoModelForCausalLM.from_pretrained(model_id, dtype=dtype).to(device)
    if adapter_path:
        from peft import PeftModel

        model = PeftModel.from_pretrained(model, adapter_path)
    model.eval()

    if mode == "postcn":
        bos_id = tokenizer.convert_tokens_to_ids("<bos>")
        dir_id = tokenizer.convert_tokens_to_ids("<d2s>")
        sep_id = tokenizer.convert_tokens_to_ids("<sep>")
        eos_id = tokenizer.convert_tokens_to_ids("<eos>")
        preds: list[str] = []
        for text in inputs:
            ids = [bos_id, dir_id] + tokenizer.encode(text, add_special_tokens=False) + [sep_id]
            inp = torch.tensor([ids], device=device)
            with torch.no_grad():
                out = model.generate(
                    inp,
                    max_new_tokens=128,
                    do_sample=False,
                    eos_token_id=eos_id,
                    pad_token_id=tokenizer.pad_token_id,
                )
            decoded = tokenizer.decode(out[0, len(ids) :], skip_special_tokens=True)
            preds.append(decoded.strip().splitlines()[0] if decoded.strip() else "")
        return preds

    prompts: list[str] = []
    for text in inputs:
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT_D2S},
            {"role": "user", "content": text},
        ]
        prompts.append(
            tokenizer.apply_chat_template(
                messages,
                tokenize=False,
                add_generation_prompt=True,
                enable_thinking=False,
            )
        )

    preds = []
    for i in range(0, len(prompts), batch_size):
        batch = prompts[i : i + batch_size]
        enc = tokenizer(batch, return_tensors="pt", padding=True, truncation=True, max_length=256).to(device)
        prompt_len = enc["input_ids"].shape[1]
        with torch.no_grad():
            out = model.generate(
                **enc,
                max_new_tokens=128,
                do_sample=False,
                pad_token_id=tokenizer.pad_token_id,
            )
        decoded = tokenizer.batch_decode(out[:, prompt_len:], skip_special_tokens=True)
        preds.extend(d.strip().splitlines()[0] if d.strip() else "" for d in decoded)
    return preds


def run_mlx_model(
    model_id: str,
    inputs: list[str],
    *,
    adapter_path: str | None = None,
    lexicon: dict[str, dict] | None = None,
) -> list[str]:
    from mlx_lm import generate, load
    from mlx_lm.sample_utils import make_sampler

    model, tokenizer = load(model_id, adapter_path=adapter_path)
    sampler = make_sampler(temp=0.0)
    preds: list[str] = []
    for text in inputs:
        sys_prompt = SYSTEM_PROMPT_D2S
        if lexicon:
            hints = lookup_hints(text, lexicon, max_hints=5)
            if hints:
                hint_str = ", ".join(f"{d}->{s}" for d, s in hints)
                sys_prompt = f"{SYSTEM_PROMPT_D2S}\n참고 제주어 사전: {hint_str}"
        messages = [
            {"role": "system", "content": sys_prompt},
            {"role": "user", "content": text},
        ]
        try:
            prompt = tokenizer.apply_chat_template(
                messages,
                tokenize=False,
                add_generation_prompt=True,
                enable_thinking=False,
            )
        except TypeError:
            prompt = tokenizer.apply_chat_template(
                messages,
                tokenize=False,
                add_generation_prompt=True,
            )
        out = generate(model, tokenizer, prompt=prompt, max_tokens=160, sampler=sampler, verbose=False)
        cleaned = out.strip().splitlines()[0] if out.strip() else ""
        preds.append(cleaned)
    return preds


def main() -> None:
    parser = argparse.ArgumentParser(description="Benchmark Jeju -> Standard Korean models.")
    parser.add_argument("--test-file", type=Path, default=Path("data/processed/test_sealed.jsonl"))
    parser.add_argument("--model-id", required=True)
    parser.add_argument("--model-type", choices=["seq2seq", "postcn", "qwen_chat", "mlx_chat"], required=True)
    parser.add_argument("--adapter-path", default=None)
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--batch-size", type=int, default=8)
    parser.add_argument("--out-json", type=Path, default=None)
    parser.add_argument("--save-predictions", type=Path, default=None)
    parser.add_argument("--lexicon", type=Path, default=None)
    args = parser.parse_args()

    rows = load_test_set(args.test_file, limit=args.limit)
    inputs = [r["dialect"] for r in rows]
    refs = [r["standard"] for r in rows]
    diffs = [r.get("difficulty", "unknown") for r in rows]
    lexicon = json.loads(args.lexicon.read_text(encoding="utf-8")) if args.lexicon else None

    t0 = time.time()
    if args.model_type == "seq2seq":
        preds = run_seq2seq_model(args.model_id, inputs, batch_size=args.batch_size)
    elif args.model_type == "mlx_chat":
        preds = run_mlx_model(args.model_id, inputs, adapter_path=args.adapter_path, lexicon=lexicon)
    else:
        preds = run_causal_model(
            args.model_id,
            inputs,
            adapter_path=args.adapter_path,
            mode=args.model_type,
            batch_size=args.batch_size,
        )
    elapsed = round(time.time() - t0, 2)

    report = {
        "model_id": args.model_id,
        "adapter_path": args.adapter_path,
        "model_type": args.model_type,
        "elapsed_sec": elapsed,
        "samples_per_sec": round(len(rows) / max(elapsed, 1e-6), 2),
        "metrics": evaluate_predictions(preds, refs, diffs),
        "sample_outputs": [
            {"dialect": d, "ref": r, "pred": p, "difficulty": df}
            for d, r, p, df in list(zip(inputs, refs, preds, diffs))[:10]
        ],
    }

    print(json.dumps(report, ensure_ascii=False, indent=2))
    if args.out_json:
        args.out_json.parent.mkdir(parents=True, exist_ok=True)
        args.out_json.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.save_predictions:
        args.save_predictions.parent.mkdir(parents=True, exist_ok=True)
        with args.save_predictions.open("w", encoding="utf-8") as f:
            for row, pred in zip(rows, preds):
                rec = {
                    "dialect": row["dialect"],
                    "ref": row["standard"],
                    "pred": pred,
                    "difficulty": row.get("difficulty", "unknown"),
                    "age": row.get("age", "unknown"),
                    "topic": row.get("topic", "unknown"),
                    "extracted": row.get("extracted", ""),
                }
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
