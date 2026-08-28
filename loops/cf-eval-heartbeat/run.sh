#!/usr/bin/env bash
# Content-factory knowledge-fitness heartbeat. See CHARTER.md.
set -u
LANE=heartbeat
LOOP_DIR="$(cd "$(dirname "$0")" && pwd)"
PROMPT_FILE="$LOOP_DIR/PROMPT.md"
BUDGET=6.00
TIMEOUT_S=5400
LOCKDIR="$LOOP_DIR/.lock.d"
LOG="$LOOP_DIR/run.log"
STATE="$LOOP_DIR/STATE.md"
STALE_S=$((6 * 3600))
TODAY="$(date +%F)"
RUN_DIR="$LOOP_DIR/runs/$TODAY"

if ! mkdir "$LOCKDIR" 2>/dev/null; then
  if [ -f "$LOCKDIR/started" ] && [ $(( $(date +%s) - $(cat "$LOCKDIR/started" 2>/dev/null || echo 0) )) -gt "$STALE_S" ]; then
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
mkdir -p "$RUN_DIR"

# Runner-owned mechanical scores — the LLM does not get to skip this.
if ! python3 "$LOOP_DIR/evals/run_eval.py" --out "$RUN_DIR" >> "$LOG" 2>&1; then
  printf '| %s | %s | RUNNER-FAIL | mechanical run_eval.py failed |\n' "$TODAY" "$LANE" >> "$STATE"
  echo "$(date -Is) END $LANE exit=mech-fail" >> "$LOG"
  exit 1
fi

LOG_OFFSET=$(stat -c%s "$LOG" 2>/dev/null || echo 0)
timeout "$TIMEOUT_S" claude -p "$(cat "$PROMPT_FILE")" \
  --strict-mcp-config --setting-sources "" \
  --allowedTools "Bash,Read,Write,Edit,Grep,Glob" \
  --permission-mode acceptEdits --max-budget-usd "$BUDGET" >> "$LOG" 2>&1
RC=$?
echo "$(date -Is) END $LANE exit=$RC" >> "$LOG"

FAIL=""
[ $RC -eq 124 ] && FAIL="timeout after ${TIMEOUT_S}s"
[ $RC -ne 0 ] && [ $RC -ne 124 ] && FAIL="exit code $RC"
tail -c "+$((LOG_OFFSET + 1))" "$LOG" 2>/dev/null | grep -q "Exceeded USD budget" && FAIL="budget cap \$$BUDGET exceeded${FAIL:+; $FAIL}"
if [ -n "$FAIL" ]; then
  printf '| %s | %s | RUNNER-FAIL | %s |\n' "$TODAY" "$LANE" "$FAIL" >> "$STATE"
  echo "$(date -Is) RUNNER-FAIL $FAIL" >> "$LOG"
  # Mechanical scores still exist; fitness-check can DRY/FAIL honestly.
fi

FIT="$("$LOOP_DIR/../fitness-check.sh" cf-eval-heartbeat 2>&1)" || true
echo "$(date -Is) $FIT" >> "$LOG"
echo "- $TODAY runner: $FIT" >> "$STATE"
echo "$FIT"
