#!/usr/bin/env bash
# Knowledge Architect loop — PRODUCTION lane runner (see CHARTER.md)
LANE=production
PROMPT_FILE="$(dirname "$0")/PRODUCTION-PROMPT.md"
BUDGET=10.00
TIMEOUT_S=10800              # 3 h
MODEL_ARGS=""                # top default model on purpose: writing quality is the highest priority
source "$(dirname "$0")/lib-runner.sh"
