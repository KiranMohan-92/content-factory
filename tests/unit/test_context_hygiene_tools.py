"""Unit tests for ACE Playbook loader and top-k CONTENT-CONTEXT.md query CLI."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

from content_factory.playbook import (
    bump_bullet_counter,
    filter_bullets_for_phase,
    format_playbook_injection,
    parse_active_bullets,
)

CF_ROOT = Path(__file__).resolve().parents[2]


def _load_query_mod():
    path = CF_ROOT / "scripts" / "query_context.py"
    spec = importlib.util.spec_from_file_location("query_context", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_playbook_excludes_archived_and_filters_by_phase(tmp_path: Path):
    pb = tmp_path / "PLAYBOOK.md"
    pb.write_text(
        "# ACE playbook\n\n"
        "- id: S-003\n  bucket: knowledge-graph\n  helpful: 2\n  harmful: 0\n  text: Emit explanation_graph.json.\n\n"
        "- id: S-005\n  bucket: practicality\n  helpful: 1\n  harmful: 0\n  text: Include >=3 timed strategies.\n\n"
        "- id: S-006\n  bucket: derivation\n  helpful: 1\n  harmful: 0\n  text: Reuse winner mechanism tokens.\n\n"
        "## Archived (Resolved)\n\n"
        "- id: S-010\n  status: resolved\n  bucket: derivation\n  helpful: 2\n  harmful: 0\n  text: Stale infra bug.\n",
        encoding="utf-8",
    )

    active = parse_active_bullets(pb)
    assert [b.id for b in active] == ["S-003", "S-005", "S-006"]

    analysis = filter_bullets_for_phase(active, "analysis")
    assert [b.id for b in analysis] == ["S-003", "S-006"]

    writing = filter_bullets_for_phase(active, "writing")
    assert [b.id for b in writing] == ["S-005", "S-006"]

    block = format_playbook_injection("writing", playbook_path=pb)
    assert "[S-005]" in block and "[S-006]" in block
    assert "S-010" not in block
    assert len(block) < 2000

    assert bump_bullet_counter(pb, "S-005", "helpful") == 2
    reloaded = {b.id: b for b in parse_active_bullets(pb)}
    assert reloaded["S-005"].helpful == 2


def test_query_context_returns_compact_relevant_matches():
    qc = _load_query_mod()
    entries = qc.parse_context_file(CF_ROOT / "CONTENT-CONTEXT.md")
    assert len(entries) >= 50

    matches = qc.query_entries(entries, "agentic payments, mandate gap, Arup 25.6M deepfake", top_k=5)
    assert matches
    joined = "\n".join(e.text for _, e in matches)
    assert "Arup" in joined or "Mandate gap" in joined or "mandate gap" in joined.lower()

    report = qc.format_query_report("agentic-payments", "mandate gap, Arup", matches, len(entries))
    assert len(report) <= 4000  # <1K tokens vs ~21K raw file


def test_query_context_surfaces_ma_et_al_verification_note():
    qc = _load_query_mod()
    entries = qc.parse_context_file(CF_ROOT / "CONTENT-CONTEXT.md")
    matches = qc.query_entries(entries, "verification gap, Ma et al 2026, delegation", top_k=6)
    assert any("Ma et al." in e.text for _, e in matches)
