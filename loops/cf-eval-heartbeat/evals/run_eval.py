#!/usr/bin/env python3
"""Runner-owned mechanical eval. Called by run.sh BEFORE the LLM heartbeat.

Writes:
  <out>/scores.json
  <out>/graphs/<slug>.json
  <out>/summary.md
and appends a row to EVAL-HISTORY.md.
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOOP = HERE.parent
sys.path.insert(0, str(LOOP))

from evals.corpus import (  # noqa: E402
    default_context,
    default_outputs,
    find_topics,
    read_text,
    workspace_root,
)

ROOT = workspace_root()
from evals.extract_graph import extract_graph  # noqa: E402
from evals.pipeline_flags import pipeline_flags  # noqa: E402
from evals.score_graph import score_graph  # noqa: E402

DIMS = ("knowledge_novelty", "hard_to_vary", "derivation", "practicality")


def mean_or_none(xs):
    return round(statistics.mean(xs), 2) if xs else None


def evaluate(outputs_dir: Path, context_path: Path, limit: int) -> dict:
    context = read_text(context_path)
    topics = find_topics(outputs_dir, limit=limit)
    scored = []
    graphs = []
    for t in topics:
        analysis = read_text(t["analysis"])
        article = read_text(t["article"])
        graph = extract_graph(t["slug"], analysis, article)
        scores = score_graph(graph, context)
        scores["slug"] = t["slug"]
        scores["analysis"] = str(t["analysis"])
        scores["article"] = str(t["article"]) if t["article"] else None
        scores["parseable"] = bool(graph.winner_id) and len(graph.by_type("conjecture")) >= 1
        scored.append(scores)
        graphs.append(graph)
    corpus = {
        dim: mean_or_none([s["dimensions"][dim]["score"] for s in scored])
        for dim in DIMS
    }
    corpus["composite"] = mean_or_none([s["composite"] for s in scored])
    parseable = [s for s in scored if s["parseable"]]
    corpus_p = {
        dim: mean_or_none([s["dimensions"][dim]["score"] for s in parseable])
        for dim in DIMS
    }
    corpus_p["composite"] = mean_or_none([s["composite"] for s in parseable])
    return {
        "date": date.today().isoformat(),
        "topic_count": len(scored),
        "parseable_count": len(parseable),
        "topics": scored,
        "corpus_means": corpus,
        "corpus_means_parseable": corpus_p,
        "pipeline": pipeline_flags(ROOT),
        "insufficient_corpus": len(parseable) < 2,
        "graphs": [g.to_dict() for g in graphs],
    }


def write_summary(result: dict) -> str:
    cm = result["corpus_means"]
    pipe = result["pipeline"]
    lines = [
        f"# Mechanical eval {result['date']}",
        "",
        f"Topics scored: {result['topic_count']} (parseable v2 analysis: {result.get('parseable_count')})",
        "",
        "## Corpus means (0–10, runner-owned)",
        "",
        f"- knowledge_novelty: {cm.get('knowledge_novelty')}",
        f"- hard_to_vary: {cm.get('hard_to_vary')}",
        f"- derivation: {cm.get('derivation')}",
        f"- practicality: {cm.get('practicality')}",
        f"- composite: {cm.get('composite')}",
        "",
        "## Parseable-only means (analysis.md has Explanation N + winner)",
        "",
        f"- knowledge_novelty: {result.get('corpus_means_parseable', {}).get('knowledge_novelty')}",
        f"- hard_to_vary: {result.get('corpus_means_parseable', {}).get('hard_to_vary')}",
        f"- derivation: {result.get('corpus_means_parseable', {}).get('derivation')}",
        f"- practicality: {result.get('corpus_means_parseable', {}).get('practicality')}",
        f"- composite: {result.get('corpus_means_parseable', {}).get('composite')}",
        "",
        "## Pipeline static flags",
        "",
        f"- production_suspended: {pipe['production_suspended']}",
        f"- self_mutation_alive: {pipe['self_mutation_alive']}",
        f"- pending_human_proposals: {pipe['pending_human_proposals']}",
        f"- last_production_pass: {pipe['last_production_pass']}",
        f"- explanation_graph_artifacts: {pipe['explanation_graph_artifacts']}",
        f"- static: {pipe['static']}",
    ]
    for reason in pipe.get("static_reasons") or []:
        lines.append(f"  - {reason}")
    lines += ["", "## Per topic", ""]
    for t in result["topics"]:
        d = t["dimensions"]
        lines.append(
            f"- `{t['slug']}` composite {t['composite']} · "
            f"nov {d['knowledge_novelty']['score']} · "
            f"htv {d['hard_to_vary']['score']} · "
            f"der {d['derivation']['score']} · "
            f"prac {d['practicality']['score']} · "
            f"winner: {t.get('winner_label')}"
        )
    lines.append("")
    return "\n".join(lines)


def append_history(result: dict) -> None:
    hist = LOOP / "EVAL-HISTORY.md"
    if not hist.exists():
        hist.write_text(
            "# EVAL-HISTORY — mechanical snapshots (appended by run_eval.py)\n\n"
            "> Compare rows across prompt-hash / playbook changes. LLM prose is not\n"
            "> the score; these four numbers plus `static` are.\n\n"
            "| date | n/parseable | novelty | htv | derivation | practicality | composite | parseable_composite | static |\n"
            "|---|---|---|---|---|---|---|---|---|\n",
            encoding="utf-8",
        )
    cm = result["corpus_means"]
    cp = result.get("corpus_means_parseable") or {}
    row = (
        f"| {result['date']} | {result['topic_count']}/{result.get('parseable_count')} | "
        f"{cm.get('knowledge_novelty')} | {cm.get('hard_to_vary')} | "
        f"{cm.get('derivation')} | {cm.get('practicality')} | "
        f"{cm.get('composite')} | {cp.get('composite')} | "
        f"{str(result['pipeline']['static']).lower()} |\n"
    )
    existing = hist.read_text(encoding="utf-8")
    if row not in existing:
        with hist.open("a", encoding="utf-8") as f:
            f.write(row)


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--limit", type=int, default=6)
    p.add_argument("--outputs", type=Path, default=default_outputs())
    p.add_argument("--context", type=Path, default=default_context())
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    result = evaluate(args.outputs, args.context, args.limit)
    graphs = result.pop("graphs")
    gdir = args.out / "graphs"
    gdir.mkdir(exist_ok=True)
    for g in graphs:
        (gdir / f"{g['topic']}.json").write_text(
            json.dumps(g, indent=2), encoding="utf-8"
        )
    (args.out / "scores.json").write_text(
        json.dumps(result, indent=2), encoding="utf-8"
    )
    (args.out / "summary.md").write_text(write_summary(result), encoding="utf-8")
    append_history(result)
    print(write_summary(result))
    print(f"Wrote {args.out / 'scores.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
