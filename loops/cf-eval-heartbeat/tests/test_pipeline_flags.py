from pathlib import Path

import sys

HERE = Path(__file__).resolve().parent
LOOP = HERE.parent
sys.path.insert(0, str(LOOP))

from evals.corpus import workspace_root
from evals.pipeline_flags import pipeline_flags


def test_live_workspace_reports_hold_lifted_but_still_no_pass():
    root = workspace_root()
    flags = pipeline_flags(root)
    assert flags["production_suspended"] is False
    assert flags["self_mutation_alive"] is True
    assert flags["last_production_pass"] is None
    assert flags["explanation_graph_artifacts"] >= 0
    assert isinstance(flags["static"], bool)
