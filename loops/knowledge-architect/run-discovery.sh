#!/usr/bin/env bash
# Knowledge Architect loop — DISCOVERY lane runner (see CHARTER.md)
LANE=discovery
PROMPT_FILE="$(dirname "$0")/DISCOVERY-PROMPT.md"
BUDGET=5.00                  # top model ≈5x sonnet pricing; sonnet run fit in $2 (2026-07-03)
TIMEOUT_S=2400               # 40 min
MODEL_ARGS=""                # top default model per user request 2026-07-04: discovery quality matters too
source "$(dirname "$0")/lib-runner.sh"
