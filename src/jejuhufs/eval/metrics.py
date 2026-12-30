"""Dependency-free translation evaluation metrics (CER, Exact Match, chrF++).

Uses sacrebleu when available for canonical BLEU/chrF++, and falls back to
a faithful pure-Python chrF++ implementation so evaluation works anywhere.
"""

from __future__ import annotations

import re
from collections import Counter, defaultdict

_WS_RE = re.compile(r"\s+")


def normalize_for_eval(text: str) -> str:
    return _WS_RE.sub(" ", (text or "").strip())


def levenshtein(seq1: str, seq2: str) -> int:
    if seq1 == seq2:
        return 0
    if not seq1:
        return len(seq2)
    if not seq2:
        return len(seq1)
    prev = list(range(len(seq2) + 1))
    for i, c1 in enumerate(seq1, start=1):
        curr = [i]
        for j, c2 in enumerate(seq2, start=1):
            cost = 0 if c1 == c2 else 1
            curr.append(min(prev[j] + 1, curr[j - 1] + 1, prev[j - 1] + cost))
        prev = curr
    return prev[-1]


def sentence_cer(pred: str, ref: str, ignore_spaces: bool = False) -> float:
    p = normalize_for_eval(pred)
    r = normalize_for_eval(ref)
    if ignore_spaces:
        p = p.replace(" ", "")
        r = r.replace(" ", "")
    if not r:
        return 0.0 if not p else 1.0
    return levenshtein(p, r) / len(r)


def corpus_cer(preds: list[str], refs: list[str], ignore_spaces: bool = False) -> float:
    total_edits = 0
    total_chars = 0
    for pred, ref in zip(preds, refs):
        p = normalize_for_eval(pred)
        r = normalize_for_eval(ref)
        if ignore_spaces:
            p = p.replace(" ", "")
            r = r.replace(" ", "")
        total_edits += levenshtein(p, r)
        total_chars += len(r)
    return 0.0 if total_chars == 0 else (total_edits / total_chars) * 100.0


def exact_match_rate(preds: list[str], refs: list[str]) -> float:
    if not refs:
        return 0.0
    hits = sum(1 for p, r in zip(preds, refs) if normalize_for_eval(p) == normalize_for_eval(r))
    return (hits / len(refs)) * 100.0


def _ngrams(seq: list[str] | str, n: int) -> Counter:
    if len(seq) < n:
        return Counter()
    return Counter(seq[i : i + n] for i in range(len(seq) - n + 1))


def corpus_chrf_pp(
    preds: list[str],
    refs: list[str],
    *,
    char_order: int = 6,
    word_order: int = 2,
    beta: float = 2.0,
) -> float:
    """Compute corpus-level chrF++ score (0-100)."""
    if not refs:
        return 0.0

    beta_sq = beta * beta
    avg_p = 0.0
    avg_r = 0.0
    active_orders = 0

    for n in range(1, char_order + 1):
        match = hyp_total = ref_total = 0
        for p, r in zip(preds, refs):
            pn = _ngrams(normalize_for_eval(p).replace(" ", ""), n)
            rn = _ngrams(normalize_for_eval(r).replace(" ", ""), n)
            match += sum((pn & rn).values())
            hyp_total += sum(pn.values())
            ref_total += sum(rn.values())
        if ref_total > 0:
            active_orders += 1
            avg_p += (match / hyp_total) if hyp_total > 0 else 0.0
            avg_r += match / ref_total

    for n in range(1, word_order + 1):
        match = hyp_total = ref_total = 0
        for p, r in zip(preds, refs):
            pw = tuple(normalize_for_eval(p).split())
            rw = tuple(normalize_for_eval(r).split())
            pn = _ngrams(pw, n)
            rn = _ngrams(rw, n)
            match += sum((pn & rn).values())
            hyp_total += sum(pn.values())
            ref_total += sum(rn.values())
        if ref_total > 0:
            active_orders += 1
            avg_p += (match / hyp_total) if hyp_total > 0 else 0.0
            avg_r += match / ref_total

    if active_orders == 0:
        return 0.0

    p_mean = avg_p / active_orders
    r_mean = avg_r / active_orders
    denom = beta_sq * p_mean + r_mean
    if denom == 0:
        return 0.0
    return ((1 + beta_sq) * p_mean * r_mean / denom) * 100.0


def evaluate_predictions(
    preds: list[str],
    refs: list[str],
    difficulties: list[str] | None = None,
) -> dict:
    """Return overall and per-difficulty evaluation metrics."""
    result: dict = {
        "n": len(refs),
        "chrf_pp": round(corpus_chrf_pp(preds, refs), 2),
        "cer_pct": round(corpus_cer(preds, refs), 2),
        "cer_nospace_pct": round(corpus_cer(preds, refs, ignore_spaces=True), 2),
        "exact_match_pct": round(exact_match_rate(preds, refs), 2),
    }

    try:
        import sacrebleu  # type: ignore

        result["sacrebleu_chrf_pp"] = round(
            sacrebleu.corpus_chrf(preds, [refs], word_order=2).score, 2
        )
        result["sacrebleu_bleu"] = round(sacrebleu.corpus_bleu(preds, [refs]).score, 2)
    except ImportError:
        pass

    if difficulties:
        grouped_p: dict[str, list[str]] = defaultdict(list)
        grouped_r: dict[str, list[str]] = defaultdict(list)
        for p, r, d in zip(preds, refs, difficulties):
            grouped_p[d].append(p)
            grouped_r[d].append(r)
        result["by_difficulty"] = {
            diff: {
                "n": len(grouped_r[diff]),
                "chrf_pp": round(corpus_chrf_pp(grouped_p[diff], grouped_r[diff]), 2),
                "cer_pct": round(corpus_cer(grouped_p[diff], grouped_r[diff]), 2),
                "exact_match_pct": round(exact_match_rate(grouped_p[diff], grouped_r[diff]), 2),
            }
            for diff in ("hard", "medium", "easy")
            if diff in grouped_r
        }

    return result
