#!/usr/bin/env python3
"""Top-K Anti-Repetition & Verification Query CLI for CONTENT-CONTEXT.md.

Replaces full-file reads of `CONTENT-CONTEXT.md` (~21K tokens) with a compiled,
bounded (<900-token) projection of the most relevant prior concepts, examples,
and verification warnings for a new topic.

Usage:
    python scripts/query_context.py --topic "verification-gap" --concepts "delegation,hard-to-vary,ma et al"
    python scripts/query_context.py --topic "agentic-payments" --concepts "mandate gap,arup,deepfake" --top-k 6
"""
from __future__ import annotations

import argparse
import math
import re
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Sequence

DEFAULT_CONTEXT = Path(__file__).resolve().parents[1] / "CONTENT-CONTEXT.md"
TOKEN_RE = re.compile(r"[a-z0-9]+")
STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "from", "into", "over", "under",
    "about", "not", "are", "was", "were", "have", "has", "had", "been", "being",
    "how", "why", "what", "when", "where", "which", "your", "their", "its", "can",
    "will", "should", "must", "only", "more", "most", "very", "just", "than",
    "then", "also", "used", "full", "explained", "concept", "status", "date",
}


@dataclass(frozen=True)
class ContextEntry:
    section: str
    kind: str  # "table" | "bullet" | "verification"
    text: str
    tokens: frozenset[str]


def _tokenize(text: str) -> list[str]:
    return [t for t in TOKEN_RE.findall(text.lower()) if len(t) > 1 and t not in STOPWORDS]


def parse_context_file(path: Path) -> List[ContextEntry]:
    if not path.is_file():
        raise FileNotFoundError(f"CONTENT-CONTEXT.md not found: {path}")

    entries: list[ContextEntry] = []
    h2 = "General"
    h3 = ""

    for raw_line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("---"):
            continue
        if line.startswith("## "):
            h2 = line[3:].strip()
            h3 = ""
            continue
        if line.startswith("### "):
            h3 = line[4:].strip()
            continue

        section = f"{h2} > {h3}" if h3 else h2

        # Skip markdown table header/separator rows
        if line.startswith("|"):
            if re.match(r"^\|[\s:|-]+\|$", line):
                continue
            low = line.lower()
            if "| concept |" in low or "| example |" in low or "| topic |" in low:
                continue
            cleaned = " | ".join(c.strip() for c in line.strip("|").split("|") if c.strip())
            toks = frozenset(_tokenize(section + " " + cleaned))
            if toks:
                entries.append(ContextEntry(section=section, kind="table", text=cleaned, tokens=toks))
            continue

        if line.startswith("- ") or line.startswith("* "):
            cleaned = line[2:].strip()
            kind = "verification" if "verification" in section.lower() else "bullet"
            toks = frozenset(_tokenize(section + " " + cleaned))
            if toks:
                entries.append(ContextEntry(section=section, kind=kind, text=cleaned, tokens=toks))

    return entries


def query_entries(
    entries: Sequence[ContextEntry],
    query_text: str,
    top_k: int = 6,
) -> List[tuple[float, ContextEntry]]:
    q_tokens = _tokenize(query_text)
    if not q_tokens or not entries:
        return []

    n_docs = len(entries)
    df: Counter[str] = Counter()
    for e in entries:
        for tok in e.tokens:
            df[tok] += 1

    q_set = set(q_tokens)
    q_phrases = [p.strip().lower() for p in re.split(r"[,;/]+", query_text) if len(p.strip()) >= 3]

    scored: list[tuple[float, ContextEntry]] = []
    for e in entries:
        overlap = q_set & e.tokens
        if not overlap:
            continue
        score = sum(math.log((n_docs + 1) / (df[t] + 1)) + 1.0 for t in overlap)
        haystack = (e.section + " " + e.text).lower()
        for phrase in q_phrases:
            if phrase in haystack:
                score += 3.0
        if e.kind == "verification":
            score *= 1.25
        scored.append((round(score, 3), e))

    scored.sort(key=lambda x: (-x[0], x[1].section, x[1].text))
    return scored[:top_k]


def format_query_report(
    topic: str,
    concepts: str,
    matches: Sequence[tuple[float, ContextEntry]],
    total_entries: int,
    max_chars: int = 3600,
) -> str:
    lines = [
        f"# Compiled Context Brief — `{topic}`",
        f"> Queried {total_entries} indexed entries from `CONTENT-CONTEXT.md` (concepts: `{concepts or topic}`).",
        "",
    ]
    if not matches:
        lines.append("No overlapping prior concepts or examples found. Safe to explain from first principles.")
        return "\n".join(lines) + "\n"

    lines.append("## Top Overlapping Concepts, Examples & Verification Notes")
    used = sum(len(l) + 1 for l in lines)
    for score, entry in matches:
        tag = "VERIFY" if entry.kind == "verification" else entry.kind.upper()
        snippet = entry.text if len(entry.text) <= 360 else entry.text[:357] + "..."
        row = f"- **[{tag} | {score:.1f}] `{entry.section}`:** {snippet}"
        if used + len(row) + 1 > max_chars:
            break
        lines.append(row)
        used += len(row) + 1

    lines.extend(
        [
            "",
            "## Repetition Rule",
            "- Do not re-explain already-covered mechanisms from scratch; build on or link them, and honor any `[VERIFY]` warnings above.",
        ]
    )
    return "\n".join(lines) + "\n"


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Top-k anti-repetition query over CONTENT-CONTEXT.md.")
    parser.add_argument("--topic", required=True, help="Slug or title of the upcoming piece")
    parser.add_argument("--concepts", default="", help="Comma-separated key concepts/examples to check")
    parser.add_argument("--top-k", type=int, default=6, help="Maximum matching entries to return (default: 6)")
    parser.add_argument("--context-file", type=Path, default=DEFAULT_CONTEXT, help="Path to CONTENT-CONTEXT.md")
    args = parser.parse_args(argv)

    try:
        entries = parse_context_file(args.context_file)
    except FileNotFoundError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    q = f"{args.topic.replace('-', ' ')} , {args.concepts}".strip(" ,")
    matches = query_entries(entries, q, top_k=args.top_k)
    print(format_query_report(args.topic, args.concepts, matches, len(entries)), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
