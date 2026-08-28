#!/usr/bin/env bash
# Shared runner logic for all knowledge-architect lanes. Sourced by run-*.sh which set:
#   LANE (discovery|production|meta), PROMPT_FILE, BUDGET, TIMEOUT_S, MODEL_ARGS (array-ish string)
set -u
LOOP_DIR="$(cd "$(dirname "${BASH_SOURCE[1]}")" && pwd)"
PROMPT_FILE="$LOOP_DIR/$(basename "$PROMPT_FILE")"   # absolute, survives the cd below
LOCKDIR="$LOOP_DIR/.lock.d"
LOG="$LOOP_DIR/run.log"
STATE="$LOOP_DIR/STATE.md"
STALE_S=$((6 * 3600))   # a lock older than 6h is presumed dead and cleared

# Atomic lock via mkdir; clear stale locks from crashed runs.
if ! mkdir "$LOCKDIR" 2>/dev/null; then
  if [ -f "$LOCKDIR/started" ] && [ $(( $(date +%s) - $(cat "$LOCKDIR/started" 2>/dev/null || echo 0) )) -gt $STALE_S ]; then
    echo "$(date -Is) CLEAR stale lock (pid $(cat "$LOCKDIR/pid" 2>/dev/null || echo '?'))" >> "$LOG"
    rm -rf "$LOCKDIR"; mkdir "$LOCKDIR" || { echo "$(date -Is) SKIP $LANE: lock race" >> "$LOG"; exit 0; }
  else
    echo "$(date -Is) SKIP $LANE: lock held" >> "$LOG"; exit 0
  fi
fi
date +%s > "$LOCKDIR/started"; echo $$ > "$LOCKDIR/pid"
trap 'rm -rf "$LOCKDIR"' EXIT

ROOT="$(cd "$LOOP_DIR/../.." && pwd)"
cd "$ROOT"
export PATH="/home/KnowledgeArchitect/.nvm/versions/node/v24.11.1/bin:/home/KnowledgeArchitect/.local/bin:$PATH"

echo "$(date -Is) START $LANE" >> "$LOG"
LOG_OFFSET=$(stat -c%s "$LOG" 2>/dev/null || echo 0)   # error detection must not see previous runs' output
# Trimmed session: skip MCP servers + all settings/CLAUDE.md/hooks — measured 2026-07-03:
# $0.178/turn full env vs $0.065/turn trimmed; overhead ate the whole $1–2 budget before any work.
# (--bare breaks auth; this combination keeps login.) Lane prompts are self-contained by design,
# so we grant the needed tools explicitly.
timeout "$TIMEOUT_S" claude -p "$(cat "$PROMPT_FILE")" $MODEL_ARGS \
  --strict-mcp-config --setting-sources "" \
  --allowedTools "Bash,Read,Write,Edit,Grep,Glob,WebSearch,WebFetch,Task" \
  --permission-mode acceptEdits --max-budget-usd "$BUDGET" >> "$LOG" 2>&1
RC=$?
echo "$(date -Is) END $LANE exit=$RC" >> "$LOG"

# The runner (not the LLM) keeps STATE.md truthful about infrastructure failures.
FAIL=""
[ $RC -eq 124 ] && FAIL="timeout after ${TIMEOUT_S}s"
[ $RC -ne 0 ] && [ $RC -ne 124 ] && FAIL="exit code $RC"
tail -c "+$((LOG_OFFSET + 1))" "$LOG" | grep -q "Exceeded USD budget" && FAIL="budget cap \$$BUDGET exceeded${FAIL:+; $FAIL}"
if [ -n "$FAIL" ]; then
  printf '| %s | %s | RUNNER-FAIL | %s |\n' "$(date +%F)" "$LANE" "$FAIL" >> "$STATE"
  exit 1
fi
exit 0
