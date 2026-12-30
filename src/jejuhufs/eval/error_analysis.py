"""Quantitative error analysis for Jeju -> Standard Korean translation predictions.

Categorizes errors into actionable buckets:
- exact_match: normalized pred == ref
- benign_spacing_or_punct: identical after stripping whitespace/punctuation
- under_translated: pred still equals dialect or retains raw Jeju suffix/token
- over_edited_or_hallucinated: length drift > 30% or high edit distance vs both ref & dialect
- lexical_or_ending_mismatch: remaining dialect/standard conversion errors

Also computes breakdown by difficulty, age group, and topic (e.g., 먹거리, 여행지).
"""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

from jejuhufs.eval.metrics import corpus_cer, corpus_chrf_pp, exact_match_rate, normalize_for_eval, sentence_cer

_STRIP_PUNCT_WS = re.compile(r"[\s.,?!~\"'()]+")
_JEJU_SUFFIX_RE = re.compile(r"(?:마씨|수다|쿠다|주게|랜|난이|그네|으네|허난|허멍|허염|햄수다|닮아)(?:\b|$)")


def strip_punct_ws(text: str) -> str:
    return _STRIP_PUNCT_WS.sub("", text or "")


def classify_error(dialect: str, ref: str, pred: str) -> str:
    p = normalize_for_eval(pred)
    r = normalize_for_eval(ref)
    d = normalize_for_eval(dialect)

    if p == r:
        return "exact_match"
    if strip_punct_ws(p) == strip_punct_ws(r):
        return "benign_spacing_or_punct"
    if p == d or (_JEJU_SUFFIX_RE.search(p) and not _JEJU_SUFFIX_RE.search(r)):
        return "under_translated"

    len_ratio = abs(len(p) - len(r)) / max(len(r), 1)
    if len_ratio > 0.30 or sentence_cer(p, r) > 0.45:
        return "over_edited_or_hallucinated"
    return "lexical_or_ending_mismatch"


def analyze_predictions(records: list[dict]) -> dict:
    cats: Counter[str] = Counter()
    by_age: dict[str, list[dict]] = defaultdict(list)
    by_topic: dict[str, list[dict]] = defaultdict(list)
    worst_cases: list[dict] = []
    under_examples: list[dict] = []
    over_examples: list[dict] = []

    for rec in records:
        d, r, p = rec["dialect"], rec["ref"], rec["pred"]
        cat = classify_error(d, r, p)
        cats[cat] += 1
        by_age[rec.get("age", "unknown")].append(rec)
        by_topic[rec.get("topic", "unknown")].append(rec)

        cer_val = round(sentence_cer(p, r) * 100.0, 2)
        item = {
            "category": cat,
            "cer_pct": cer_val,
            "difficulty": rec.get("difficulty", "unknown"),
            "age": rec.get("age", "unknown"),
            "topic": rec.get("topic", "unknown"),
            "dialect": d,
            "ref": r,
            "pred": p,
            "extracted": rec.get("extracted", ""),
        }
        if cat != "exact_match":
            worst_cases.append(item)
        if cat == "under_translated" and len(under_examples) < 15:
            under_examples.append(item)
        if cat == "over_edited_or_hallucinated" and len(over_examples) < 15:
            over_examples.append(item)

    worst_cases.sort(key=lambda x: x["cer_pct"], reverse=True)

    def _group_metrics(grouped: dict[str, list[dict]], min_n: int = 10) -> dict:
        out = {}
        for k, items in sorted(grouped.items(), key=lambda kv: -len(kv[1])):
            if len(items) < min_n:
                continue
            ps = [x["pred"] for x in items]
            rs = [x["ref"] for x in items]
            out[k] = {
                "n": len(items),
                "chrf_pp": round(corpus_chrf_pp(ps, rs), 2),
                "cer_pct": round(corpus_cer(ps, rs), 2),
                "exact_match_pct": round(exact_match_rate(ps, rs), 2),
            }
        return out

    n = len(records)
    return {
        "n": n,
        "error_breakdown": {
            k: {"count": v, "pct": round((v / max(n, 1)) * 100.0, 2)}
            for k, v in cats.most_common()
        },
        "effective_accuracy_pct": round(
            ((cats["exact_match"] + cats["benign_spacing_or_punct"]) / max(n, 1)) * 100.0, 2
        ),
        "by_age": _group_metrics(by_age, min_n=10),
        "by_topic_top": _group_metrics(by_topic, min_n=15),
        "under_translated_samples": under_examples[:10],
        "over_edited_samples": over_examples[:10],
        "worst_10_by_cer": worst_cases[:10],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze Jeju translation prediction errors.")
    parser.add_argument("--preds-jsonl", type=Path, required=True)
    parser.add_argument("--out-json", type=Path, default=None)
    args = parser.parse_args()

    records = [
        json.loads(line)
        for line in args.preds_jsonl.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    report = analyze_predictions(records)
    text = json.dumps(report, ensure_ascii=False, indent=2)
    print(text)
    if args.out_json:
        args.out_json.parent.mkdir(parents=True, exist_ok=True)
        args.out_json.write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
