"""Extract a typed explanation graph from analysis.md + article.md.

The graph is the knowledge artifact. The article is a projection of it.
Parsing is deterministic so Deutsch tests can be scored without the writer's model.
"""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List, Optional


NODE_TYPES = (
    "problem",
    "conjecture",
    "mechanism",
    "strategy",
    "prediction",
    "substitution",
)
EDGE_TYPES = (
    "derives",
    "varies",
    "implements",
    "predicts",
    "criticizes",
)


@dataclass
class Node:
    id: str
    type: str
    label: str
    meta: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Edge:
    src: str
    dst: str
    type: str
    meta: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ExplanationGraph:
    topic: str
    nodes: List[Node] = field(default_factory=list)
    edges: List[Edge] = field(default_factory=list)
    winner_id: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "topic": self.topic,
            "winner_id": self.winner_id,
            "nodes": [asdict(n) for n in self.nodes],
            "edges": [asdict(e) for e in self.edges],
        }

    def by_type(self, node_type: str) -> List[Node]:
        return [n for n in self.nodes if n.type == node_type]

    def node(self, node_id: str) -> Optional[Node]:
        return next((n for n in self.nodes if n.id == node_id), None)


_EXPL_RE = re.compile(r"^### Explanation\s+(\d+):\s*(.+)$", re.M)
_SCORE_RE = re.compile(r"\*\*Score:\s*(\d+)\s*/\s*5", re.I)
_HABIT_RE = re.compile(
    r"\*\*Habit\s+(\d+)\s+[—\-]+\s+([^*]+?)\*\*\s*(?:\(~?([^)]+)\))?",
    re.I,
)
_TIME_RE = re.compile(
    r"~?\s*(\d+\s*[-–]?\s*\d*\s*(?:minutes?|minute|min|hours?|hour|h))\b",
    re.I,
)
_SIGNAL_RE = re.compile(r"\*?First signal:?\*?\s*(.+)", re.I)
_BREAKS_RE = re.compile(r"→\s*breaks", re.I)
_STILL_RE = re.compile(r"→\s*still", re.I)
_THIS_WEEK_HEADING = re.compile(
    r"^##\s+.*(?:this week|what to actually do|practical)\b", re.I | re.M
)


def _slug(text: str, limit: int = 48) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return (s or "x")[:limit]


def _block_between(text: str, start: int, end: int) -> str:
    return text[start:end].strip()


def _test_block(expl_body: str, test_name: str) -> str:
    pattern = re.compile(
        rf"\*\*{re.escape(test_name)}\*\*[\s\S]*?(?=\n\s*\d+\.\s+\*\*|\n\*\*Score:|\Z)",
        re.I,
    )
    m = pattern.search(expl_body)
    return m.group(0) if m else ""


def _verdict(block: str) -> Optional[str]:
    m = re.search(r"\*\*[^*]+\*\*:\s*(PASS|FAIL)", block, re.I)
    if m:
        return m.group(1).upper()
    m = re.search(r":\s*(PASS|FAIL)\b", block, re.I)
    return m.group(1).upper() if m else None


def _causal_chain(mech_block: str) -> str:
    m = re.search(r"Causal chain:\s*(.+)", mech_block, re.I | re.S)
    if not m:
        return ""
    return m.group(1).split("\n")[0].strip()


def extract_problem(analysis: str) -> str:
    m = re.search(
        r"##\s+Problem Restatement\s+(.+?)(?=\n## |\Z)", analysis, re.S | re.I
    )
    if not m:
        return ""
    return re.sub(r"\s+", " ", m.group(1)).strip()[:400]


def extract_explanations(analysis: str) -> List[Dict[str, Any]]:
    matches = list(_EXPL_RE.finditer(analysis))
    out: List[Dict[str, Any]] = []
    for i, m in enumerate(matches):
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(analysis)
        body = analysis[start:end]
        score_m = _SCORE_RE.search(body)
        htv = _test_block(body, "Hard-to-Vary")
        mech = _test_block(body, "Mechanism")
        rej = _test_block(body, "Rejectability")
        out.append(
            {
                "n": int(m.group(1)),
                "title": m.group(2).strip(),
                "body": body,
                "score": int(score_m.group(1)) if score_m else None,
                "htv_verdict": _verdict(htv),
                "htv_block": htv,
                "breaks": len(_BREAKS_RE.findall(htv)),
                "still": len(_STILL_RE.findall(htv)),
                "mechanism_verdict": _verdict(mech),
                "causal_chain": _causal_chain(mech),
                "rejectability_verdict": _verdict(rej),
                "falsifier": _first_falsifier(rej),
            }
        )
    return out


def _first_falsifier(block: str) -> str:
    m = re.search(r"Falsification(?: conditions)?:\s*(.+)", block, re.I)
    if not m:
        return ""
    return m.group(1).split("\n")[0].strip()[:300]


def pick_winner(explanations: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    if not explanations:
        return None
    scored = [e for e in explanations if e["score"] is not None]
    pool = scored or explanations
    brief = [e for e in pool if "brief thesis" in e["title"].lower()]
    if brief:
        best_brief = max(brief, key=lambda e: e["score"] or 0)
        if (best_brief["score"] or 0) >= max(e["score"] or 0 for e in pool) - 1:
            return best_brief
    return max(pool, key=lambda e: (e["score"] is not None, e["score"] or -1))


def extract_strategies(article: str) -> List[Dict[str, Any]]:
    if not article:
        return []
    week = _THIS_WEEK_HEADING.search(article)
    section = article[week.start() :] if week else article
    nxt = re.search(r"\n##\s+", section[8:])
    if week and nxt:
        section = section[: nxt.start() + 8]

    habits = list(_HABIT_RE.finditer(section))
    strategies: List[Dict[str, Any]] = []
    if habits:
        for i, m in enumerate(habits):
            start = m.end()
            end = habits[i + 1].start() if i + 1 < len(habits) else len(section)
            body = section[start:end]
            sig = _SIGNAL_RE.search(body)
            time = (m.group(3) or "").strip() or _first_time(body)
            strategies.append(
                {
                    "label": m.group(2).strip().rstrip("."),
                    "time_cost": time,
                    "first_signal": (sig.group(1).strip() if sig else ""),
                    "body": body.strip()[:500],
                    "this_week": bool(week),
                }
            )
        return strategies

    # Fallback: bullets under a this-week heading.
    if week:
        for bullet in re.findall(r"^[\-\*]\s+(.+)$", section, re.M):
            strategies.append(
                {
                    "label": bullet.strip()[:160],
                    "time_cost": _first_time(bullet),
                    "first_signal": "",
                    "body": bullet.strip(),
                    "this_week": True,
                }
            )
    return strategies


def _first_time(text: str) -> str:
    m = _TIME_RE.search(text)
    return m.group(1).strip() if m else ""


def extract_graph(
    topic: str,
    analysis: str,
    article: str = "",
) -> ExplanationGraph:
    graph = ExplanationGraph(topic=topic)
    problem = extract_problem(analysis)
    if problem:
        graph.nodes.append(Node("problem", "problem", problem))

    explanations = extract_explanations(analysis)
    winner = pick_winner(explanations)
    for expl in explanations:
        cid = f"c{expl['n']}"
        graph.nodes.append(
            Node(
                cid,
                "conjecture",
                expl["title"],
                {
                    "n": expl["n"],
                    "score_5": expl["score"],
                    "htv": expl["htv_verdict"],
                    "mechanism": expl["mechanism_verdict"],
                    "breaks": expl["breaks"],
                    "still": expl["still"],
                    "is_winner": bool(winner and winner["n"] == expl["n"]),
                },
            )
        )
        if problem:
            graph.edges.append(Edge("problem", cid, "criticizes"))
        if expl["causal_chain"]:
            mid = f"m{expl['n']}"
            graph.nodes.append(
                Node(mid, "mechanism", expl["causal_chain"], {"n": expl["n"]})
            )
            graph.edges.append(Edge(cid, mid, "derives"))
        if expl["falsifier"]:
            pid = f"p{expl['n']}"
            graph.nodes.append(
                Node(pid, "prediction", expl["falsifier"], {"n": expl["n"]})
            )
            graph.edges.append(Edge(cid, pid, "predicts"))
        for k in range(expl["breaks"]):
            sid = f"sub{expl['n']}b{k}"
            graph.nodes.append(
                Node(sid, "substitution", f"swap-{expl['n']}-breaks-{k}", {"breaks": True})
            )
            graph.edges.append(Edge(cid, sid, "varies", {"breaks": True}))
        for k in range(expl["still"]):
            sid = f"sub{expl['n']}s{k}"
            graph.nodes.append(
                Node(sid, "substitution", f"swap-{expl['n']}-still-{k}", {"breaks": False})
            )
            graph.edges.append(Edge(cid, sid, "varies", {"breaks": False}))

    if winner:
        graph.winner_id = f"c{winner['n']}"
        winner_mech = f"m{winner['n']}"
        for i, strat in enumerate(extract_strategies(article), start=1):
            sid = f"s{i}"
            graph.nodes.append(
                Node(
                    sid,
                    "strategy",
                    strat["label"],
                    {
                        "time_cost": strat["time_cost"],
                        "first_signal": strat["first_signal"],
                        "this_week": strat["this_week"],
                        "body": strat["body"],
                    },
                )
            )
            graph.edges.append(Edge(graph.winner_id, sid, "implements"))
            if graph.node(winner_mech):
                graph.edges.append(Edge(winner_mech, sid, "derives"))

    return graph
