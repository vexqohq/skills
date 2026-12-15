#!/usr/bin/env python3
"""Measure objective writing-style metrics from one or more sample files.

Zero external dependencies (Python 3 standard library only).
Usage:
  python3 measure_samples.py sample1.md [sample2.md ...] [--json]
"""
import argparse
import collections
import json
import math
import re
import sys
from pathlib import Path

CONTRACTIONS_RE = re.compile(
    r"\b(?:i'm|i've|i'll|i'd|you're|you've|you'll|you'd|we're|we've|we'll|"
    r"they're|they've|they'll|it's|that's|there's|here's|what's|who's|"
    r"don't|doesn't|didn't|won't|wouldn't|can't|couldn't|shouldn't|isn't|aren't|"
    r"wasn't|weren't|haven't|hasn't|hadn't|let's)\b",
    re.I,
)

STOPWORDS = {
    "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for", "of",
    "with", "by", "from", "is", "are", "was", "were", "be", "been", "being",
    "have", "has", "had", "do", "does", "did", "will", "would", "could", "should",
    "that", "this", "these", "those", "it", "its", "as", "if", "so", "not", "no",
    "your", "you", "my", "me", "we", "our", "they", "them", "their", "he", "she",
}


def strip_code_fences(text: str) -> str:
    return re.sub(r"```[\s\S]*?```", " ", text)


def split_sentences(text: str) -> list[str]:
    clean = re.sub(r"https?://\S+", "", text)
    chunks = re.split(r"(?<=[.!?])\s+|\n{2,}", clean)
    out = []
    for c in chunks:
        c = c.strip(" \t\r\n-*#>")
        if re.search(r"[A-Za-z0-9]", c):
            out.append(c)
    return out


def measure(texts: list[str]) -> dict:
    combined = "\n\n".join(strip_code_fences(t) for t in texts)
    words = re.findall(r"[A-Za-z0-9]+(?:['’][A-Za-z]+)?", combined)
    total_words = len(words)
    scale = 1000.0 / total_words if total_words else 0.0

    sentences = split_sentences(combined)
    sent_lengths = [len(re.findall(r"[A-Za-z0-9]+(?:['’][A-Za-z]+)?", s)) for s in sentences]
    sent_lengths = [n for n in sent_lengths if n > 0]

    avg_sent = round(sum(sent_lengths) / len(sent_lengths), 1) if sent_lengths else 0.0
    if len(sent_lengths) > 1:
        var = sum((x - avg_sent) ** 2 for x in sent_lengths) / len(sent_lengths)
        std_sent = round(math.sqrt(var), 1)
    else:
        std_sent = 0.0

    short_pct = round(100.0 * sum(1 for x in sent_lengths if x <= 8) / len(sent_lengths), 1) if sent_lengths else 0.0
    long_pct = round(100.0 * sum(1 for x in sent_lengths if x >= 20) / len(sent_lengths), 1) if sent_lengths else 0.0
    fragments = sum(1 for x in sent_lengths if x <= 4)

    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", combined) if p.strip()]
    single_sent_paras = sum(1 for p in paragraphs if len(split_sentences(p)) == 1)
    single_para_pct = round(100.0 * single_sent_paras / len(paragraphs), 1) if paragraphs else 0.0

    lower_words = [w.lower().replace("’", "'") for w in words]
    pronouns = {
        "i": sum(1 for w in lower_words if w in {"i", "i'm", "i've", "i'll", "i'd", "my", "me"}),
        "you": sum(1 for w in lower_words if w in {"you", "you're", "you've", "you'll", "you'd", "your"}),
        "we": sum(1 for w in lower_words if w in {"we", "we're", "we've", "we'll", "our", "us"}),
    }

    norm = combined.replace("’", "'")
    punct_per_1k = {
        "em_dashes": round(len(re.findall(r"—|--", norm)) * scale, 2),
        "ellipses": round(len(re.findall(r"\.\.\.|…", norm)) * scale, 2),
        "colons": round(norm.count(":") * scale, 2),
        "semicolons": round(norm.count(";") * scale, 2),
        "exclamations": round(norm.count("!") * scale, 2),
        "questions": round(norm.count("?") * scale, 2),
        "parentheticals": round(len(re.findall(r"\([^)]+\)", norm)) * scale, 2),
    }

    contractions = len(CONTRACTIONS_RE.findall(norm))
    lowercase_starts = sum(1 for s in sentences if s and s[0].islower())
    lowercase_start_pct = round(100.0 * lowercase_starts / len(sentences), 1) if sentences else 0.0

    # Top recurring non-trivial bigrams and trigrams
    bigrams = collections.Counter(
        f"{lower_words[i]} {lower_words[i+1]}"
        for i in range(len(lower_words) - 1)
        if not (lower_words[i] in STOPWORDS and lower_words[i+1] in STOPWORDS)
    )
    trigrams = collections.Counter(
        f"{lower_words[i]} {lower_words[i+1]} {lower_words[i+2]}"
        for i in range(len(lower_words) - 2)
        if sum(1 for x in lower_words[i:i+3] if x not in STOPWORDS) >= 2
    )

    confidence = "high" if total_words >= 2000 else ("medium" if total_words >= 500 else "low")

    return {
        "samples_count": len(texts),
        "total_words": total_words,
        "confidence_tier": confidence,
        "sentences": {
            "count": len(sent_lengths),
            "average_words": avg_sent,
            "std_dev_words": std_sent,
            "range": [min(sent_lengths), max(sent_lengths)] if sent_lengths else [0, 0],
            "short_pct_lte_8": short_pct,
            "long_pct_gte_20": long_pct,
            "very_short_fragments_lte_4": fragments,
            "lowercase_start_pct": lowercase_start_pct,
        },
        "paragraphs": {
            "count": len(paragraphs),
            "single_sentence_pct": single_para_pct,
        },
        "punctuation_per_1000_words": punct_per_1k,
        "contractions_per_1000_words": round(contractions * scale, 2),
        "pronoun_counts": pronouns,
        "top_bigrams": [k for k, c in bigrams.most_common(12) if c >= 2],
        "top_trigrams": [k for k, c in trigrams.most_common(10) if c >= 2],
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Measure objective writing-style metrics.")
    ap.add_argument("files", nargs="*", help="Sample text/markdown files (reads stdin if omitted)")
    ap.add_argument("--json", action="store_true", help="Emit JSON output")
    args = ap.parse_args()

    texts = []
    if args.files:
        for f in args.files:
            p = Path(f)
            if not p.exists():
                print(f"Error: file not found: {f}", file=sys.stderr)
                return 2
            texts.append(p.read_text(encoding="utf-8", errors="ignore"))
    else:
        raw = sys.stdin.read()
        if not raw.strip():
            print("Error: provide sample files or pipe text on stdin.", file=sys.stderr)
            return 2
        texts.append(raw)

    result = measure(texts)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"Samples: {result['samples_count']} | Words: {result['total_words']} | Confidence: {result['confidence_tier']}")
        s = result["sentences"]
        print(f"Sentences: {s['count']} | Avg: {s['average_words']}w (sd {s['std_dev_words']}w, range {s['range'][0]}-{s['range'][1]}w)")
        print(f"Short (<=8w): {s['short_pct_lte_8']}% | Long (>=20w): {s['long_pct_gte_20']}% | Lowercase starts: {s['lowercase_start_pct']}%")
        print(f"Single-sentence paragraphs: {result['paragraphs']['single_sentence_pct']}%")
        print("Punctuation / 1,000 words:", ", ".join(f"{k}={v}" for k, v in result["punctuation_per_1000_words"].items()))
        print("Contractions / 1,000 words:", result["contractions_per_1000_words"])
        print("Pronouns:", result["pronoun_counts"])
        if result["top_bigrams"]:
            print("Recurring bigrams:", ", ".join(result["top_bigrams"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
