"""Bucket-filtered ACE (Agentic Context Engineering) Playbook loader for Content Factory.

Reads itemized bullets from `loops/cf-eval-heartbeat/PLAYBOOK.md`, strictly excludes
archived/resolved bullets, and returns only phase-relevant operational constraints
(~300-500 tokens per phase) to close the ACE Reflector -> Curator -> Generator loop
without context distraction.

CLI usage:
    PYTHONPATH=src python -m content_factory.playbook --phase analysis
    PYTHONPATH=src python -m content_factory.playbook --phase writing
"""
from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Optional

PHASE_BUCKETS: dict[str, set[str]] = {
    "analysis": {"knowledge-graph", "derivation"},
    "writing": {"novelty", "practicality", "derivation"},
    "editing": {"knowledge-graph", "practicality", "novelty"},
}

BULLET_ID_RE = re.compile(r"^\s*-\s+id:\s*([A-Za-z0-9_-]+)\s*$")
FIELD_RE = re.compile(r"^\s+(status|bucket|helpful|harmful|text):\s*(.*)$")


@dataclass(frozen=True)
class PlaybookBullet:
    id: str
    bucket: str
    text: str
    helpful: int = 0
    harmful: int = 0
    status: str = "active"


def default_playbook_path(base_dir: Optional[Path] = None) -> Optional[Path]:
    """Locate `loops/cf-eval-heartbeat/PLAYBOOK.md` relative to base_dir or package root."""
    starts: list[Path] = []
    if base_dir is not None:
        starts.append(Path(base_dir).resolve())
    starts.append(Path(__file__).resolve())

    for start in starts:
        for p in (start, *start.parents):
            cand = p / "loops" / "cf-eval-heartbeat" / "PLAYBOOK.md"
            if cand.is_file():
                return cand
    return None


def parse_active_bullets(playbook_path: Path) -> List[PlaybookBullet]:
    """Parse active (non-archived, non-resolved) itemized bullets from PLAYBOOK.md."""
    if not playbook_path.is_file():
        return []

    bullets: list[PlaybookBullet] = []
    cur: dict[str, str] | None = None

    def _flush() -> None:
        nonlocal cur
        if not cur:
            return
        status = cur.get("status", "active").strip().lower()
        if status not in {"resolved", "archived", "retired"} and cur.get("text"):
            bullets.append(
                PlaybookBullet(
                    id=cur["id"].strip(),
                    bucket=cur.get("bucket", "").strip().lower(),
                    text=cur["text"].strip(),
                    helpful=int(cur.get("helpful", "0") or 0),
                    harmful=int(cur.get("harmful", "0") or 0),
                    status=status,
                )
            )
        cur = None

    for line in playbook_path.read_text(encoding="utf-8", errors="replace").splitlines():
        if re.match(r"^##\s+Archived\b", line, re.I):
            _flush()
            break
        m_id = BULLET_ID_RE.match(line)
        if m_id:
            _flush()
            cur = {"id": m_id.group(1)}
            continue
        if cur is None:
            continue
        m_field = FIELD_RE.match(line)
        if m_field:
            cur[m_field.group(1)] = m_field.group(2).strip()
        elif line.startswith("    ") and "text" in cur:
            cur["text"] += " " + line.strip()

    _flush()
    return bullets


def filter_bullets_for_phase(
    bullets: Iterable[PlaybookBullet],
    phase: str,
) -> List[PlaybookBullet]:
    """Return active bullets whose bucket matches the given pipeline phase."""
    allowed = PHASE_BUCKETS.get(phase.strip().lower(), set())
    if not allowed:
        return []
    return [b for b in bullets if b.bucket in allowed]


def format_playbook_injection(
    phase: str,
    playbook_path: Optional[Path] = None,
    base_dir: Optional[Path] = None,
) -> str:
    """Compile a compact phase-scoped ACE prompt block (or empty string if none apply)."""
    path = playbook_path or default_playbook_path(base_dir)
    if path is None or not path.is_file():
        return ""
    matched = filter_bullets_for_phase(parse_active_bullets(path), phase)
    if not matched:
        return ""

    lines = [
        f"## Active ACE Playbook Constraints (Phase: {phase.lower()})",
        "Apply these verified rules from `loops/cf-eval-heartbeat/PLAYBOOK.md` and cite applied IDs in handoff notes:",
    ]
    for b in matched:
        lines.append(f"- **[{b.id}] ({b.bucket}; +{b.helpful}/-{b.harmful}):** {b.text}")
    return "\n".join(lines) + "\n"


def bump_bullet_counter(
    playbook_path: Path,
    bullet_id: str,
    field: str = "helpful",
) -> int:
    """Increment `helpful` or `harmful` for a single bullet ID in-place without rewriting prose."""
    if field not in {"helpful", "harmful"}:
        raise ValueError(f"Unsupported counter field: {field}")
    lines = playbook_path.read_text(encoding="utf-8", errors="replace").splitlines()
    in_target = False
    new_val: int | None = None
    out: list[str] = []

    for line in lines:
        m_id = BULLET_ID_RE.match(line)
        if m_id:
            in_target = m_id.group(1) == bullet_id
        if in_target:
            m_cnt = re.match(rf"^(\s+{field}:\s*)(\d+)(\s*)$", line)
            if m_cnt:
                new_val = int(m_cnt.group(2)) + 1
                line = f"{m_cnt.group(1)}{new_val}{m_cnt.group(3)}"
                in_target = False
        out.append(line)

    if new_val is None:
        raise KeyError(f"Playbook bullet '{bullet_id}' with field '{field}' not found in {playbook_path}")

    playbook_path.write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
    return new_val


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Load bucket-filtered ACE Playbook bullets for a phase.")
    parser.add_argument("--phase", required=True, choices=sorted(PHASE_BUCKETS.keys()))
    parser.add_argument("--playbook", type=Path, help="Explicit path to PLAYBOOK.md")
    args = parser.parse_args(argv)

    block = format_playbook_injection(args.phase, playbook_path=args.playbook)
    if not block:
        print(f"(no active ACE bullets matched phase={args.phase})")
        return 0
    print(block, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
