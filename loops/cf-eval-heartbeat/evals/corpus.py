"""Locate recent content-factory topics that can be graph-scored."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Dict, List, Optional

SKIP_DIR_NAMES = {
    "published articles",
    "untitled",
    "video",
    "nolan-factory",
    "node_modules",
    "passion",
    "scroll-world",
}


def _mtime(path: Path) -> float:
    try:
        return path.stat().st_mtime
    except OSError:
        return 0.0


def article_path(topic_dir: Path) -> Optional[Path]:
    for rel in ("final/article.md", "drafts/article.md"):
        p = topic_dir / rel
        if p.is_file() and p.stat().st_size > 200:
            return p
    return None


def analysis_path(topic_dir: Path) -> Optional[Path]:
    p = topic_dir / "analysis.md"
    if p.is_file() and p.stat().st_size > 200:
        return p
    return None


def find_topics(outputs_dir: Path, limit: int = 6) -> List[Dict]:
    if not outputs_dir.is_dir():
        return []
    found: List[Dict] = []
    for child in outputs_dir.iterdir():
        if not child.is_dir():
            continue
        if child.name.lower() in SKIP_DIR_NAMES:
            continue
        analysis = analysis_path(child)
        if analysis is None:
            continue
        found.append(
            {
                "slug": child.name,
                "dir": child,
                "analysis": analysis,
                "article": article_path(child),
                "mtime": _mtime(analysis),
            }
        )
    found.sort(key=lambda t: t["mtime"], reverse=True)
    return found[:limit]


def read_text(path: Optional[Path]) -> str:
    if path is None or not path.is_file():
        return ""
    return path.read_text(encoding="utf-8", errors="replace")


def workspace_root() -> Path:
    """Workspace (myprojects) or content-factory repo root.

    Layouts:
    - myprojects/loops/cf-eval-heartbeat  → returns myprojects
    - content-factory/loops/cf-eval-heartbeat → returns content-factory
    """
    env = os.environ.get("CF_ROOT")
    if env:
        return Path(env)
    here = Path(__file__).resolve()
    for p in here.parents:
        if (p / "content-factory" / "outputs").is_dir() and (p / "loops").is_dir():
            return p
        if (p / "outputs").is_dir() and (p / "agents").is_dir() and (p / "loops").is_dir():
            return p
    return here.parents[3] if len(here.parents) >= 3 else Path.cwd()


def default_outputs() -> Path:
    root = workspace_root()
    nested = root / "content-factory" / "outputs"
    if nested.is_dir():
        return nested
    return root / "outputs"


def default_context() -> Path:
    root = workspace_root()
    for cand in (
        root / "content-factory-production" / "CONTENT-CONTEXT.md",
        root / "content-factory" / "CONTENT-CONTEXT.md",
        root / "CONTENT-CONTEXT.md",
    ):
        if cand.is_file():
            return cand
    return root / "CONTENT-CONTEXT.md"
