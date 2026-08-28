"""Mechanical flags on whether the content-factory loop is actually evolving.

These are not LLM judgments. They exist because a quality pipeline that never
mutates is static regardless of how good its prompts look on disk.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Dict


PROP_STATUS = re.compile(
    r"^\*\*Status\*\*:\s*(.+)$",
    re.I | re.M,
)
APPLIED_RE = re.compile(r"applied\((\d{4}-\d{2}-\d{2})", re.I)
AWAITING = re.compile(r"^\*\*Status\*\*:.*awaiting-human", re.I | re.M)
SUSPENDED = re.compile(r"PRODUCTION-SUSPENDED")
PROD_PASS = re.compile(
    r"^\|\s*(20\d{2}-\d{2}-\d{2})\s*\|\s*production\b.*\bPASS\b",
    re.I | re.M,
)
PROD_FAIL = re.compile(
    r"^\|\s*(20\d{2}-\d{2}-\d{2})\s*\|\s*production\b",
    re.I | re.M,
)


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace") if path.is_file() else ""


def pipeline_flags(root: Path) -> Dict:
    ka = root / "loops" / "knowledge-architect"
    state_raw = re.sub(r"<!--.*?-->", "", _read(ka / "STATE.md"), flags=re.S)
    # Historical run-log rows mention the old hold; only the Flags block is live.
    flags_block = re.split(r"\n## ", state_raw, maxsplit=1)[0]
    state = flags_block
    proposals = _read(ka / "PROPOSALS.md")
    heartbeat_playbook = _read(root / "loops" / "cf-eval-heartbeat" / "PLAYBOOK.md")

    applied_dates = APPLIED_RE.findall(proposals)
    awaiting = len(AWAITING.findall(proposals))
    last_prod = None
    for m in PROD_FAIL.finditer(state_raw):
        last_prod = m.group(1)
    last_pass = None
    for m in PROD_PASS.finditer(state_raw):
        last_pass = m.group(1)

    playbook_items = len(re.findall(r"^-\s+id:\s+\S+", heartbeat_playbook, re.M))
    graph_artifacts = 0
    outputs = root / "content-factory" / "outputs"
    if outputs.is_dir():
        graph_artifacts = sum(
            1 for p in outputs.glob("*/explanation_graph.json") if p.is_file()
        )

    suspended = bool(SUSPENDED.search(state))
    static_reasons = []
    if suspended:
        static_reasons.append("PRODUCTION-SUSPENDED since knowledge-architect STATE")
    if last_pass is None:
        static_reasons.append("no production PASS row in STATE.md")
    if not applied_dates:
        static_reasons.append("no applied self-mutation in PROPOSALS.md")
    if graph_artifacts == 0:
        static_reasons.append("no topic emits explanation_graph.json")
    if playbook_items == 0:
        static_reasons.append("ACE playbook empty or missing itemized ids")

    return {
        "production_suspended": suspended,
        "pending_human_proposals": awaiting,
        "applied_mutations": applied_dates,
        "last_production_row": last_prod,
        "last_production_pass": last_pass,
        "explanation_graph_artifacts": graph_artifacts,
        "playbook_item_count": playbook_items,
        "self_mutation_alive": bool(applied_dates) and not suspended,
        "static": bool(static_reasons),
        "static_reasons": static_reasons,
    }
