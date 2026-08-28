"""Mechanical scores on an explanation graph. No LLM.

Four frozen dimensions (see SYSTEM-FITNESS.md). Each returns 0–10.
These are the heartbeat's executable fitness — not the editor's 9.3 rubric.
"""

from __future__ import annotations

import re
from typing import Dict, Iterable, List, Set

from .extract_graph import ExplanationGraph, Node

STOP = {
    "that", "this", "with", "from", "your", "their", "have", "been",
    "into", "about", "when", "what", "which", "where", "will", "would",
    "could", "should", "than", "then", "them", "they", "were", "just",
    "also", "only", "more", "most", "some", "such", "over", "after",
    "before", "between", "because", "through", "still", "does", "doing",
}
DEUTSCH_TERMS = {
    "deutsch", "popper", "conjecture", "criticism", "hard-to-vary",
    "hard", "vary", "rejectability", "falsifiability", "reach",
    "mechanism", "integration", "explanation", "explanations",
}
CONCEPT_ROW = re.compile(r"^\|\s*([^|]+?)\s*\|", re.M)


def tokenize(text: str) -> Set[str]:
    words = re.findall(r"[a-z][a-z0-9\-]{3,}", (text or "").lower())
    return {w for w in words if w not in STOP}


def jaccard(a: Set[str], b: Set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def context_concepts(content_context: str) -> List[str]:
    names: List[str] = []
    for m in CONCEPT_ROW.finditer(content_context or ""):
        name = m.group(1).strip()
        if not name or name.lower() in {"concept", "--------"}:
            continue
        if set(name) <= set("- "):
            continue
        names.append(name)
    return names


def containment(concept_toks: Set[str], winner_toks: Set[str]) -> float:
    """How completely a known concept is present inside the winner text.

    Jaccard treats extra words as novelty, so 'hard-to-vary explanations are
    the root of creativity' looks original against 'hard-to-vary explanations'.
    Containment does not.
    """
    if not concept_toks:
        return 0.0
    return len(concept_toks & winner_toks) / len(concept_toks)


def score_novelty(graph: ExplanationGraph, content_context: str) -> Dict:
    winner = graph.node(graph.winner_id) if graph.winner_id else None
    if winner is None:
        return {"score": 0.0, "reason": "no winner conjecture"}
    mech = graph.node(f"m{winner.id[1:]}")
    blob = " ".join([winner.label, mech.label if mech else ""])
    toks = tokenize(blob)
    concepts = context_concepts(content_context)
    overlaps = []
    for name in concepts:
        ctoks = tokenize(name)
        overlaps.append((name, jaccard(toks, ctoks), containment(ctoks, toks)))
    max_c = max((c for _, _, c in overlaps), default=0.0)
    nearest = max(overlaps, key=lambda x: x[2])[0] if overlaps else ""
    max_j = max((j for _, j, _ in overlaps), default=0.0)
    novelty = 10.0 * (1.0 - max_c)
    remix = max_c >= 0.7 and len(toks & DEUTSCH_TERMS) >= 2
    if remix:
        novelty *= 0.4
    return {
        "score": round(max(0.0, min(10.0, novelty)), 2),
        "max_containment_vs_corpus": round(max_c, 3),
        "max_jaccard_vs_corpus": round(max_j, 3),
        "nearest_concept": nearest,
        "remix_of_deutsch_ledger": remix,
        "reason": (
            "winner restates a CONTENT-CONTEXT concept"
            if max_c >= 0.7
            else "winner is not a restatement of the explained-concept ledger"
        ),
    }


def score_hard_to_vary(graph: ExplanationGraph) -> Dict:
    winner = graph.node(graph.winner_id) if graph.winner_id else None
    if winner is None:
        return {"score": 0.0, "reason": "no winner conjecture"}
    breaks = int(winner.meta.get("breaks") or 0)
    still = int(winner.meta.get("still") or 0)
    verdict = (winner.meta.get("htv") or "").upper()
    total = breaks + still
    if total == 0:
        score = 4.0 if verdict == "PASS" else 1.0 if verdict == "FAIL" else 0.0
        reason = "HTV verdict present but no documented substitutions"
    else:
        break_ratio = breaks / total
        score = 10.0 * break_ratio
        if verdict == "PASS" and breaks >= 2 and still == 0:
            score = 10.0
        if verdict == "FAIL":
            score = min(score, 3.0)
        reason = f"{breaks} breaking substitutions, {still} that still-explain"
    documented = sum(1 for n in graph.by_type("conjecture") if (n.meta.get("breaks") or 0) + (n.meta.get("still") or 0) > 0)
    return {
        "score": round(score, 2),
        "breaks": breaks,
        "still": still,
        "verdict": verdict,
        "explanations_with_substitutions": documented,
        "reason": reason,
    }


def score_derivation(graph: ExplanationGraph) -> Dict:
    winner = graph.node(graph.winner_id) if graph.winner_id else None
    strategies = graph.by_type("strategy")
    mechs = graph.by_type("mechanism")
    if winner is None:
        return {"score": 0.0, "reason": "no winner conjecture"}
    winner_mech = [m for m in mechs if m.id == f"m{winner.id[1:]}"]
    if not winner_mech:
        return {"score": 2.0 if strategies else 0.0, "reason": "winner has no causal chain"}
    mech_toks = tokenize(winner_mech[0].label)
    if not strategies:
        has_pred = any(e.src == winner.id and e.type == "predicts" for e in graph.edges)
        return {
            "score": 3.0 if has_pred else 1.0,
            "reason": "mechanism exists but no strategies to derive",
            "grounded_strategies": 0,
            "strategy_count": 0,
        }
    grounded = 0
    for s in strategies:
        stoks = tokenize(s.label + " " + str(s.meta.get("body") or ""))
        if len(stoks & mech_toks) >= 2:
            grounded += 1
    frac = grounded / len(strategies)
    has_pred = any(e.src == winner.id and e.type == "predicts" for e in graph.edges)
    score = 10.0 * frac
    if has_pred:
        score = min(10.0, score + 1.0)
    if winner.meta.get("mechanism") != "PASS":
        score *= 0.5
    return {
        "score": round(min(10.0, score), 2),
        "grounded_strategies": grounded,
        "strategy_count": len(strategies),
        "has_falsifier": has_pred,
        "reason": f"{grounded}/{len(strategies)} strategies share mechanism tokens",
    }


def score_practicality(graph: ExplanationGraph) -> Dict:
    strategies = graph.by_type("strategy")
    n = len(strategies)
    if n == 0:
        return {"score": 0.0, "reason": "no extractable strategies", "strategy_count": 0}

    def filled(nlist: Iterable[Node], key: str) -> int:
        return sum(1 for s in nlist if str(s.meta.get(key) or "").strip())

    with_time = filled(strategies, "time_cost")
    with_signal = filled(strategies, "first_signal")
    this_week = sum(1 for s in strategies if s.meta.get("this_week"))
    frac = (with_time / n + with_signal / n + (1.0 if this_week else 0.0)) / 3.0
    score = 10.0 * frac
    if n < 3:
        score = min(score, 6.0)
    vague = sum(
        1
        for s in strategies
        if re.search(r"\b(think about|be more|consider|reflect)\b", s.label, re.I)
    )
    if vague:
        score = max(0.0, score - 2.0 * vague)
    return {
        "score": round(min(10.0, score), 2),
        "strategy_count": n,
        "with_time_cost": with_time,
        "with_first_signal": with_signal,
        "this_week_section": bool(this_week),
        "vague_count": vague,
        "reason": f"{n} strategies, {with_time} timed, {with_signal} with first signal",
    }


def score_graph(graph: ExplanationGraph, content_context: str) -> Dict:
    novelty = score_novelty(graph, content_context)
    htv = score_hard_to_vary(graph)
    deriv = score_derivation(graph)
    prac = score_practicality(graph)
    # Knowledge-creation weights: novelty and HTV are the purpose; practicality
    # is the user's third question; derivation binds strategies to mechanism.
    weights = {
        "knowledge_novelty": 0.30,
        "hard_to_vary": 0.25,
        "derivation": 0.20,
        "practicality": 0.25,
    }
    parts = {
        "knowledge_novelty": novelty,
        "hard_to_vary": htv,
        "derivation": deriv,
        "practicality": prac,
    }
    composite = sum(parts[k]["score"] * w for k, w in weights.items())
    return {
        "composite": round(composite, 2),
        "weights": weights,
        "dimensions": parts,
        "winner_id": graph.winner_id,
        "winner_label": (graph.node(graph.winner_id).label if graph.winner_id else None),
        "node_counts": {t: len(graph.by_type(t)) for t in (
            "problem", "conjecture", "mechanism", "strategy", "prediction", "substitution"
        )},
    }
