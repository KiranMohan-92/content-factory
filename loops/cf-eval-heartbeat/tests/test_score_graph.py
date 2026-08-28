from pathlib import Path

import sys

HERE = Path(__file__).resolve().parent
LOOP = HERE.parent
sys.path.insert(0, str(LOOP))

from evals.extract_graph import extract_graph
from evals.score_graph import score_graph

FIX = HERE / "fixtures"


def _read(name: str) -> str:
    return (FIX / name).read_text(encoding="utf-8")


def test_good_piece_scores_high_on_htv_and_practicality():
    g = extract_graph("sample", _read("sample_analysis.md"), _read("sample_article.md"))
    s = score_graph(g, _read("sample_content_context.md"))
    assert s["dimensions"]["hard_to_vary"]["score"] >= 9.0
    assert s["dimensions"]["practicality"]["score"] >= 8.0
    assert s["dimensions"]["knowledge_novelty"]["remix_of_deutsch_ledger"] is False
    assert s["dimensions"]["derivation"]["strategy_count"] == 3
    assert s["composite"] >= 6.0


def test_remix_is_low_novelty_and_weak_htv():
    g = extract_graph("remix", _read("remix_analysis.md"), _read("vague_article.md"))
    s = score_graph(g, _read("sample_content_context.md"))
    assert s["dimensions"]["knowledge_novelty"]["remix_of_deutsch_ledger"] is True
    assert s["dimensions"]["knowledge_novelty"]["max_containment_vs_corpus"] >= 0.7
    assert s["dimensions"]["knowledge_novelty"]["score"] <= 4.0
    assert s["dimensions"]["hard_to_vary"]["score"] <= 4.0
    assert s["dimensions"]["practicality"]["score"] == 0.0


def test_invalid_inputs_are_rejected_by_low_scores_not_exceptions():
    g = extract_graph("empty", "", "")
    s = score_graph(g, "")
    assert s["composite"] == 0.0
    assert s["winner_id"] is None
