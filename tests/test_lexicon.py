"""Unit tests for leakage-free Jeju lexicon extraction and hint lookup."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from jejuhufs.data.build_lexicon import extract_lexicon_from_jsonl, lookup_hints


class LexiconTests(unittest.TestCase):
    def test_extract_and_lookup(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "train.jsonl"
            rows = [
                {"direction": "d2s", "extracted": "(닮아)/(같아), (재라)/(많이)"},
                {"direction": "d2s", "extracted": "(닮아)/(같아), (재라)/(많이)"},
                {"direction": "d2s", "extracted": "(닮아)/(같아), (노이즈)/(#노이즈)"},
                {"direction": "s2d", "extracted": "(닮아)/(같아)"},
            ]
            p.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")
            lex = extract_lexicon_from_jsonl(p, min_count=2, min_precision=0.9)
            self.assertIn("닮아", lex)
            self.assertEqual(lex["닮아"]["standard"], "같아")
            self.assertNotIn("노이즈", lex)

            hints = lookup_hints("거의 있었던 거 닮아 재라.", lex)
            self.assertEqual(hints, [("닮아", "같아"), ("재라", "많이")])


if __name__ == "__main__":
    unittest.main()
