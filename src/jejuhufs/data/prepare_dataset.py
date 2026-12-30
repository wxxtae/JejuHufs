"""Download, clean, and build speaker-disjoint Jeju dialect datasets.

Produces JSONL files formatted for Qwen3 / chat-style LoRA fine-tuning and
a sealed speaker-disjoint test set for fair baseline benchmarking.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import random
import re
import urllib.request
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

DATASET_URL = (
    "https://huggingface.co/datasets/Junhoee/Jeju-Standard-Translation/"
    "resolve/main/Jeju_Standard.csv"
)

SYSTEM_PROMPT_D2S = (
    "당신은 제주어(제주 방언)를 자연스러운 표준 한국어로 번역하는 전문가입니다. "
    "의미와 어조를 정확히 유지하고 번역문만 출력하세요."
)
SYSTEM_PROMPT_S2D = (
    "당신은 표준 한국어를 자연스러운 제주어(제주 방언)로 번역하는 전문가입니다. "
    "의미와 어조를 정확히 유지하고 번역문만 출력하세요."
)

_WS_RE = re.compile(r"\s+")
_NOISE_MARKER_RE = re.compile(r"(?:^|\s)-[가-힣a-zA-Z0-9]+-(?:\s|$)|&[^&\s]+&|\(\(|\)\)|#")


@dataclass(frozen=True)
class JejuExample:
    dialect: str
    standard: str
    speaker_profile: str
    speaker_id: str
    age: str
    topic: str
    is_dialect: bool
    extracted: str
    jaccard: float
    difficulty: str


def normalize_text(text: str) -> str:
    return _WS_RE.sub(" ", (text or "").strip())


def has_transcript_noise(text: str) -> bool:
    return bool(_NOISE_MARKER_RE.search(text))


def classify_difficulty(jaccard: float) -> str:
    if jaccard < 0.5:
        return "hard"
    if jaccard < 0.8:
        return "medium"
    return "easy"


def parse_float(value: str, default: float = 1.0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def download_csv(dest: Path, url: str = DATASET_URL, force: bool = False) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and not force:
        return dest
    print(f"Downloading {url} -> {dest} ...")
    urllib.request.urlretrieve(url, dest)
    return dest


def load_and_clean_csv(
    csv_path: Path,
    *,
    min_chars: int = 3,
    max_chars: int = 300,
    include_non_dialect: bool = False,
) -> tuple[list[JejuExample], dict[str, int]]:
    examples: list[JejuExample] = []
    seen_pairs: set[tuple[str, str]] = set()
    counts: Counter[str] = Counter()

    with csv_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            counts["raw_rows"] += 1
            is_dialect = (row.get("isDialect") or "").strip().lower() == "true"
            if not is_dialect and not include_non_dialect:
                counts["skipped_non_dialect"] += 1
                continue

            dialect = normalize_text(row.get("dialect_form", ""))
            standard = normalize_text(row.get("standard_form", ""))
            if not dialect or not standard:
                counts["skipped_empty"] += 1
                continue

            if is_dialect and dialect == standard:
                counts["skipped_identical"] += 1
                continue

            if (
                len(dialect) < min_chars
                or len(standard) < min_chars
                or len(dialect) > max_chars
                or len(standard) > max_chars
            ):
                counts["skipped_length"] += 1
                continue

            if has_transcript_noise(dialect) or has_transcript_noise(standard):
                counts["skipped_noise"] += 1
                continue

            pair = (dialect, standard)
            if pair in seen_pairs:
                counts["skipped_duplicate"] += 1
                continue
            seen_pairs.add(pair)

            speaker_id = normalize_text(row.get("speaker_id", "")) or "unknown"
            year = normalize_text(row.get("year", "")) or "unknown"
            age = normalize_text(row.get("age", "")) or "unknown"
            sex = normalize_text(row.get("sex", "")) or "unknown"
            occupation = normalize_text(row.get("occupation", "")) or "unknown"
            birthplace = normalize_text(row.get("birthplace", "")) or "unknown"
            topic = normalize_text(row.get("topic", "")) or "unknown"
            speaker_profile = "|".join([year, topic, age, sex, occupation, birthplace, speaker_id])
            extracted = normalize_text(row.get("extracted", ""))
            jaccard = parse_float(row.get("jaccard_similarity", ""), default=1.0)
            difficulty = classify_difficulty(jaccard)

            examples.append(
                JejuExample(
                    dialect=dialect,
                    standard=standard,
                    speaker_profile=speaker_profile,
                    speaker_id=speaker_id,
                    age=age,
                    topic=topic,
                    is_dialect=is_dialect,
                    extracted=extracted,
                    jaccard=jaccard,
                    difficulty=difficulty,
                )
            )

    counts["cleaned_rows"] = len(examples)
    return examples, dict(counts)


def split_by_speaker(
    examples: list[JejuExample],
    *,
    test_speaker_ratio: float = 0.08,
    val_speaker_ratio: float = 0.05,
    seed: int = 42,
) -> tuple[list[JejuExample], list[JejuExample], list[JejuExample]]:
    """Split examples strictly by speaker_profile so no profile leaks across splits."""
    by_speaker: dict[str, list[JejuExample]] = defaultdict(list)
    for ex in examples:
        by_speaker[ex.speaker_profile].append(ex)

    speakers = sorted(by_speaker.keys())
    rng = random.Random(seed)
    rng.shuffle(speakers)

    n_speakers = len(speakers)
    if n_speakers < 3:
        # Fallback for tiny synthetic unit tests
        n_test = 1 if n_speakers >= 2 else 0
        n_val = 0
    else:
        n_test = max(1, int(round(n_speakers * test_speaker_ratio)))
        n_val = max(1, int(round(n_speakers * val_speaker_ratio)))
        if n_test + n_val >= n_speakers:
            n_test = 1
            n_val = 1

    test_speakers = set(speakers[:n_test])
    val_speakers = set(speakers[n_test : n_test + n_val])

    train_ex: list[JejuExample] = []
    val_ex: list[JejuExample] = []
    test_ex: list[JejuExample] = []

    for spk, items in by_speaker.items():
        if spk in test_speakers:
            test_ex.extend(items)
        elif spk in val_speakers:
            val_ex.extend(items)
        else:
            train_ex.extend(items)

    return train_ex, val_ex, test_ex


def stratified_sample(
    examples: list[JejuExample],
    target_size: int,
    *,
    weights: dict[str, float] | None = None,
    elderly_boost: float = 1.0,
    domain_boost: float = 1.0,
    seed: int = 42,
) -> list[JejuExample]:
    """Sample examples across difficulty buckets with optional elderly/domain boost."""
    if target_size <= 0 or len(examples) <= target_size:
        return list(examples)

    weights = weights or {"hard": 0.45, "medium": 0.40, "easy": 0.15}
    buckets: dict[str, list[JejuExample]] = defaultdict(list)
    for ex in examples:
        buckets[ex.difficulty].append(ex)

    rng = random.Random(seed)

    def _priority_order(items: list[JejuExample]) -> list[JejuExample]:
        if elderly_boost <= 1.0 and domain_boost <= 1.0:
            out = list(items)
            rng.shuffle(out)
            return out
        # Weighted shuffle without replacement (Efraimidis-Spirakis key)
        scored: list[tuple[float, JejuExample]] = []
        for it in items:
            w = 1.0
            if "60" in it.age or "70" in it.age or "80" in it.age:
                w *= elderly_boost
            if it.topic in ("먹거리", "여행지(국내/해외)"):
                w *= domain_boost
            u = max(rng.random(), 1e-12)
            scored.append((u ** (1.0 / w), it))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [it for _, it in scored]

    selected: list[JejuExample] = []
    leftovers: list[JejuExample] = []

    for diff in ("hard", "medium", "easy"):
        quota = int(round(target_size * weights.get(diff, 0.0)))
        items = _priority_order(buckets.get(diff, []))
        take = min(len(items), quota)
        selected.extend(items[:take])
        leftovers.extend(items[take:])

    if len(selected) < target_size and leftovers:
        rng.shuffle(leftovers)
        selected.extend(leftovers[: target_size - len(selected)])

    selected = selected[:target_size]
    rng.shuffle(selected)
    return selected


def to_chat_record(ex: JejuExample, direction: str = "d2s") -> dict:
    if direction == "d2s":
        system_prompt = SYSTEM_PROMPT_D2S
        user_text = ex.dialect
        assistant_text = ex.standard
    elif direction == "s2d":
        system_prompt = SYSTEM_PROMPT_S2D
        user_text = ex.standard
        assistant_text = ex.dialect
    else:
        raise ValueError(f"Unsupported direction: {direction}")

    return {
        "direction": direction,
        "dialect": ex.dialect,
        "standard": ex.standard,
        "speaker_id": ex.speaker_id,
        "age": ex.age,
        "topic": ex.topic,
        "difficulty": ex.difficulty,
        "jaccard": round(ex.jaccard, 4),
        "extracted": ex.extracted,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_text},
            {"role": "assistant", "content": assistant_text},
        ],
    }


def write_jsonl(path: Path, records: list[dict]) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    h = hashlib.sha256()
    with path.open("w", encoding="utf-8") as f:
        for rec in records:
            line = json.dumps(rec, ensure_ascii=False) + "\n"
            f.write(line)
            h.update(line.encode("utf-8"))
    return h.hexdigest()


def build_dataset(
    csv_path: Path,
    out_dir: Path,
    *,
    train_size: int = 80000,
    val_size: int = 1000,
    test_size: int = 1000,
    s2d_ratio: float = 0.25,
    elderly_boost: float = 1.0,
    domain_boost: float = 1.0,
    lexicon_path: Path | None = None,
    lexicon_repeat: int = 3,
    train_filename: str = "train.jsonl",
    keep_sealed_test: bool = False,
    seed: int = 42,
) -> dict:
    examples, clean_counts = load_and_clean_csv(csv_path)
    train_pool, val_pool, test_pool = split_by_speaker(examples, seed=seed)

    # Assert zero speaker profile leakage
    train_spks = {e.speaker_profile for e in train_pool}
    val_spks = {e.speaker_profile for e in val_pool}
    test_spks = {e.speaker_profile for e in test_pool}
    assert not (train_spks & test_spks), "Speaker profile leakage between train and test!"
    assert not (train_spks & val_spks), "Speaker profile leakage between train and val!"
    assert not (val_spks & test_spks), "Speaker profile leakage between val and test!"

    train_weights = (
        {"hard": 0.55, "medium": 0.35, "easy": 0.10}
        if elderly_boost > 1.0
        else {"hard": 0.45, "medium": 0.40, "easy": 0.15}
    )
    train_sampled = stratified_sample(
        train_pool,
        train_size,
        weights=train_weights,
        elderly_boost=elderly_boost,
        domain_boost=domain_boost,
        seed=seed,
    )
    val_sampled = stratified_sample(
        val_pool, val_size, weights={"hard": 0.40, "medium": 0.40, "easy": 0.20}, seed=seed + 1
    )
    test_sampled = stratified_sample(
        test_pool, test_size, weights={"hard": 0.40, "medium": 0.40, "easy": 0.20}, seed=seed + 2
    )

    rng = random.Random(seed)
    train_records = [to_chat_record(ex, "d2s") for ex in train_sampled]
    if s2d_ratio > 0:
        n_s2d = int(round(len(train_sampled) * s2d_ratio))
        s2d_subset = rng.sample(train_sampled, min(n_s2d, len(train_sampled)))
        train_records.extend(to_chat_record(ex, "s2d") for ex in s2d_subset)

    lexicon_added = 0
    if lexicon_path and lexicon_path.exists():
        lex_data = json.loads(lexicon_path.read_text(encoding="utf-8"))
        for _ in range(max(1, lexicon_repeat)):
            for d_tok, meta in lex_data.items():
                s_tok = str(meta.get("standard", "")).strip()
                if not d_tok or not s_tok or d_tok == s_tok:
                    continue
                lex_ex = JejuExample(
                    dialect=d_tok,
                    standard=s_tok,
                    speaker_profile="lexicon",
                    speaker_id="lexicon",
                    age="lexicon",
                    topic="lexicon",
                    is_dialect=True,
                    extracted=f"({d_tok})/({s_tok})",
                    jaccard=0.0,
                    difficulty="hard",
                )
                train_records.append(to_chat_record(lex_ex, "d2s"))
                lexicon_added += 1

    rng.shuffle(train_records)

    val_records = [to_chat_record(ex, "d2s") for ex in val_sampled]
    test_records = [to_chat_record(ex, "d2s") for ex in test_sampled]

    train_sha = write_jsonl(out_dir / train_filename, train_records)
    val_sha = write_jsonl(out_dir / "val.jsonl", val_records)
    test_path = out_dir / "test_sealed.jsonl"
    if keep_sealed_test and test_path.exists():
        test_sha = hashlib.sha256(test_path.read_bytes()).hexdigest()
    else:
        test_sha = write_jsonl(test_path, test_records)

    stats = {
        "counts": clean_counts,
        "splits": {
            "train_pool": len(train_pool),
            "val_pool": len(val_pool),
            "test_pool": len(test_pool),
            "train_records": len(train_records),
            "lexicon_records": lexicon_added,
            "val_records": len(val_records),
            "test_records": len(test_records),
        },
        "speakers": {
            "train": len(train_spks),
            "val": len(val_spks),
            "test": len(test_spks),
            "overlap_train_test": len(train_spks & test_spks),
        },
        "test_difficulty": dict(Counter(e.difficulty for e in test_sampled)),
        "train_difficulty": dict(Counter(e.difficulty for e in train_sampled)),
        "train_age": dict(Counter(e.age for e in train_sampled)),
        "sha256": {
            train_filename: train_sha,
            "val.jsonl": val_sha,
            "test_sealed.jsonl": test_sha,
        },
    }
    stats_name = "stats_v2.json" if train_filename != "train.jsonl" else "stats.json"
    (out_dir / stats_name).write_text(
        json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return stats


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare speaker-disjoint Jeju dialect dataset.")
    parser.add_argument("--raw-csv", type=Path, default=Path("data/raw/Jeju_Standard.csv"))
    parser.add_argument("--out-dir", type=Path, default=Path("data/processed"))
    parser.add_argument("--download", action="store_true", help="Download CSV if missing.")
    parser.add_argument("--train-size", type=int, default=80000)
    parser.add_argument("--val-size", type=int, default=1000)
    parser.add_argument("--test-size", type=int, default=1000)
    parser.add_argument("--s2d-ratio", type=float, default=0.25)
    parser.add_argument("--elderly-boost", type=float, default=1.0)
    parser.add_argument("--domain-boost", type=float, default=1.0)
    parser.add_argument("--lexicon-path", type=Path, default=None)
    parser.add_argument("--lexicon-repeat", type=int, default=3)
    parser.add_argument("--train-filename", default="train.jsonl")
    parser.add_argument("--keep-sealed-test", action="store_true")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    if args.download or not args.raw_csv.exists():
        download_csv(args.raw_csv)

    stats = build_dataset(
        args.raw_csv,
        args.out_dir,
        train_size=args.train_size,
        val_size=args.val_size,
        test_size=args.test_size,
        s2d_ratio=args.s2d_ratio,
        elderly_boost=args.elderly_boost,
        domain_boost=args.domain_boost,
        lexicon_path=args.lexicon_path,
        lexicon_repeat=args.lexicon_repeat,
        train_filename=args.train_filename,
        keep_sealed_test=args.keep_sealed_test,
        seed=args.seed,
    )
    print(json.dumps(stats, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
