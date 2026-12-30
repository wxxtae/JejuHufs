"""Unit tests for speaker-disjoint dataset cleaning and stratification."""

from __future__ import annotations

import csv
import json
import tempfile
import unittest
from pathlib import Path

from jejuhufs.data.prepare_dataset import (
    build_dataset,
    classify_difficulty,
    load_and_clean_csv,
    split_by_speaker,
)


def _write_sample_csv(path: Path) -> None:
    fieldnames = [
        "category",
        "year",
        "topic",
        "speaker_id",
        "age",
        "sex",
        "occupation",
        "birthplace",
        "education",
        "form",
        "standard_form",
        "dialect_form",
        "isDialect",
        "extracted",
        "standard_len",
        "dialect_len",
        "linear_kernel",
        "jaccard_similarity",
    ]
    rows = []
    # 12 distinct speakers, 5 rows each = 60 rows + duplicates/non-dialect noise
    for spk in range(1, 13):
        for i in range(5):
            jacc = [0.3, 0.45, 0.6, 0.7, 0.9][i]
            rows.append(
                {
                    "category": "일상",
                    "year": "2020.0",
                    "topic": "음식",
                    "speaker_id": str(spk),
                    "age": "50대",
                    "sex": "여성",
                    "occupation": "자영업",
                    "birthplace": "제주",
                    "education": "대졸",
                    "form": "",
                    "standard_form": f"이 갈치 정말 맛있어요 화자{spk} 문장{i}",
                    "dialect_form": f"이 갈치 촘말로 맛있수다 화자{spk} 문장{i}",
                    "isDialect": "True",
                    "extracted": "(맛있수다)/(맛있어요)",
                    "standard_len": "15",
                    "dialect_len": "15",
                    "linear_kernel": "0.5",
                    "jaccard_similarity": str(jacc),
                }
            )
    # Add duplicate row
    rows.append(dict(rows[0]))
    # Add non-dialect row
    non_d = dict(rows[0])
    non_d["isDialect"] = "False"
    non_d["dialect_form"] = "표준어만 있는 문장입니다"
    non_d["standard_form"] = "표준어만 있는 문장입니다"
    rows.append(non_d)

    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


class PrepareDatasetTests(unittest.TestCase):
    def test_classify_difficulty(self) -> None:
        self.assertEqual(classify_difficulty(0.2), "hard")
        self.assertEqual(classify_difficulty(0.65), "medium")
        self.assertEqual(classify_difficulty(0.85), "easy")

    def test_clean_and_speaker_disjoint_split(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            csv_path = Path(tmp) / "sample.csv"
            out_dir = Path(tmp) / "out"
            _write_sample_csv(csv_path)

            examples, counts = load_and_clean_csv(csv_path)
            self.assertEqual(counts["cleaned_rows"], 60)
            self.assertEqual(counts["skipped_duplicate"], 1)
            self.assertEqual(counts["skipped_non_dialect"], 1)

            tr, va, te = split_by_speaker(examples, seed=42)
            self.assertTrue(tr and va and te)
            self.assertEqual(len({e.speaker_profile for e in tr} & {e.speaker_profile for e in te}), 0)
            self.assertEqual(len({e.speaker_profile for e in tr} & {e.speaker_profile for e in va}), 0)
            self.assertEqual(len({e.speaker_profile for e in va} & {e.speaker_profile for e in te}), 0)

            stats = build_dataset(
                csv_path, out_dir, train_size=30, val_size=5, test_size=5, s2d_ratio=0.2, seed=42
            )
            self.assertEqual(stats["speakers"]["overlap_train_test"], 0)
            self.assertTrue((out_dir / "train.jsonl").exists())
            self.assertTrue((out_dir / "test_sealed.jsonl").exists())

            first = json.loads((out_dir / "test_sealed.jsonl").read_text(encoding="utf-8").splitlines()[0])
            self.assertEqual(first["direction"], "d2s")
            self.assertEqual(len(first["messages"]), 3)


if __name__ == "__main__":
    unittest.main()
