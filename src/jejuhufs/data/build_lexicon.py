"""Build a leakage-free high-precision Jeju dialect lexicon from the train split only.

Parses `(dialect)/(standard)` pairs in the `extracted` column of train.jsonl
(never touching val/test) and keeps unambiguous high-precision entries for
lightweight on-device retrieval-augmented translation.
"""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

_PAIR_RE = re.compile(r"\(([^()]+)\)/\(([^()]+)\)")
_PUNCT_EDGE = ".,?!~\"'() "


def clean_token(tok: str) -> str:
    return tok.strip(_PUNCT_EDGE)


def extract_lexicon_from_jsonl(
    train_jsonl: Path,
    *,
    min_count: int = 5,
    min_precision: float = 0.85,
    min_len: int = 2,
) -> dict[str, dict]:
    counts: dict[str, Counter[str]] = defaultdict(Counter)
    with train_jsonl.open("r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            row = json.loads(line)
            if row.get("direction") != "d2s":
                continue
            extracted = row.get("extracted", "")
            for raw_d, raw_s in _PAIR_RE.findall(extracted):
                d = clean_token(raw_d)
                s = clean_token(raw_s)
                if not d or not s or d == s:
                    continue
                if len(d) < min_len or "#" in d or "#" in s or "-" in d:
                    continue
                counts[d][s] += 1

    lexicon: dict[str, dict] = {}
    for d, std_counter in counts.items():
        total = sum(std_counter.values())
        if total < min_count:
            continue
        top_std, top_cnt = std_counter.most_common(1)[0]
        precision = top_cnt / total
        if precision >= min_precision:
            lexicon[d] = {
                "standard": top_std,
                "count": total,
                "precision": round(precision, 4),
            }
    return lexicon


def lookup_hints(text: str, lexicon: dict[str, dict], max_hints: int = 6) -> list[tuple[str, str]]:
    """Return high-confidence (dialect, standard) hints present in text."""
    tokens = [clean_token(t) for t in text.split()]
    seen: set[str] = set()
    hits: list[tuple[str, str]] = []
    for tok in tokens:
        if not tok or tok in seen:
            continue
        if tok in lexicon:
            seen.add(tok)
            hits.append((tok, lexicon[tok]["standard"]))
            if len(hits) >= max_hints:
                break
    return hits


def main() -> None:
    parser = argparse.ArgumentParser(description="Build leakage-free Jeju lexicon from train.jsonl.")
    parser.add_argument("--train-jsonl", type=Path, default=Path("data/processed/train.jsonl"))
    parser.add_argument("--out-json", type=Path, default=Path("data/processed/jeju_lexicon.json"))
    parser.add_argument("--min-count", type=int, default=5)
    parser.add_argument("--min-precision", type=float, default=0.85)
    args = parser.parse_args()

    lex = extract_lexicon_from_jsonl(
        args.train_jsonl,
        min_count=args.min_count,
        min_precision=args.min_precision,
    )
    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.write_text(json.dumps(lex, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Built leakage-free Jeju lexicon: {len(lex)} entries -> {args.out_json}")


if __name__ == "__main__":
    main()
