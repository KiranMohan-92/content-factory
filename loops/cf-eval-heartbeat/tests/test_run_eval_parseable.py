from pathlib import Path

import sys

HERE = Path(__file__).resolve().parent
LOOP = HERE.parent
sys.path.insert(0, str(LOOP))

from evals.extract_graph import extract_graph
from evals.run_eval import evaluate


def test_fixture_corpus_splits_parseable(tmp_path):
    src = HERE / "fixtures"
    outputs = tmp_path / "outputs"
    good = outputs / "good"
    bad = outputs / "bad"
    good.mkdir(parents=True)
    bad.mkdir(parents=True)
    (good / "analysis.md").write_text((src / "sample_analysis.md").read_text())
    (good / "drafts").mkdir()
    (good / "drafts" / "article.md").write_text((src / "sample_article.md").read_text())
    (bad / "analysis.md").write_text("# Notes\nNo explanation headers here.\n" * 20)
    (bad / "drafts").mkdir()
    (bad / "drafts" / "article.md").write_text((src / "vague_article.md").read_text())
    ctx = src / "sample_content_context.md"
    result = evaluate(outputs, ctx, limit=6)
    assert result["topic_count"] == 2
    assert result["parseable_count"] == 1
    assert result["insufficient_corpus"] is True
    slugs = {t["slug"]: t["parseable"] for t in result["topics"]}
    assert slugs["good"] is True
    assert slugs["bad"] is False


def test_empty_analysis_is_unparseable():
    g = extract_graph("x", "# Hello\n", "")
    assert g.winner_id is None
