#!/usr/bin/env bash
# Knowledge Architect loop — META-REVIEW lane runner, monthly (see CHARTER.md)
LANE=meta
PROMPT_FILE="$(dirname "$0")/META-PROMPT.md"
BUDGET=3.00
TIMEOUT_S=3600               # 1 h
MODEL_ARGS="--model sonnet"
# Refresh statistical snapshot (EVAL-HISTORY.md) so the meta review sees current
# pass rates + prompt hashes before judging whether mutations helped or regressed.
python3 "$(dirname "$0")/eval-stats.py" || true
source "$(dirname "$0")/lib-runner.sh"
