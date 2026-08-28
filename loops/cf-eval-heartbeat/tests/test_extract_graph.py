from pathlib import Path

import sys

HERE = Path(__file__).resolve().parent
LOOP = HERE.parent
sys.path.insert(0, str(LOOP))

from evals.extract_graph import extract_graph, extract_strategies, pick_winner, extract_explanations

FIX = HERE / "fixtures"


def _read(name: str) -> str:
    return (FIX / name).read_text(encoding="utf-8")


def test_extracts_explanations_and_winner():
    analysis = _read("sample_analysis.md")
    expl = extract_explanations(analysis)
    assert len(expl) == 2
    assert expl[0]["htv_verdict"] == "PASS"
    assert expl[0]["breaks"] >= 2
    assert expl[0]["still"] == 0
    assert expl[1]["htv_verdict"] == "FAIL"
    winner = pick_winner(expl)
    assert winner["n"] == 1
    assert "Delegation" in winner["title"]


def test_extracts_strategies_with_cost_and_signal():
    strats = extract_strategies(_read("sample_article.md"))
    assert len(strats) == 3
    assert all(s["time_cost"] for s in strats)
    assert all(s["first_signal"] for s in strats)
    assert all(s["this_week"] for s in strats)


def test_graph_wires_mechanism_to_strategies():
    g = extract_graph(
        "sample",
        _read("sample_analysis.md"),
        _read("sample_article.md"),
    )
    assert g.winner_id == "c1"
    assert g.by_type("mechanism")
    assert len(g.by_type("strategy")) == 3
    assert ("c1", "implements", "s") in {(e.src, e.type, e.dst[0]) for e in g.edges}
    assert any(e.src == "m1" and e.type == "derives" for e in g.edges)


def test_vague_article_yields_no_habits():
    strats = extract_strategies(_read("vague_article.md"))
    assert strats == []
