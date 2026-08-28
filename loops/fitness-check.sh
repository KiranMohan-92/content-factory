#!/usr/bin/env bash
# Runner-owned fitness check — enforces each lane CHARTER's declared fitness signal in code,
# so the verdict comes from the runner, never from the LLM that did the work (evaluator
# outside the loop). Called by each lane's run.sh after the claude invocation.
#
# Usage:
#   fitness-check.sh <lane>              evaluate a completed run
#   fitness-check.sh gpd-heartbeat pre   snapshot progress before the run (writes .fitness-pre)
#
# Exit 0 = PASS/DRY, 1 = FAIL or NO-PROGRESS, 2 = infrastructure error (do not count as quality failure).
# Non-passing verdicts auto-append an UNTRIAGED record to loops/FAILURES.md (triaged via /harness-mine).
set -u
LOOPS="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$LOOPS/.." && pwd)"
LANE="${1:?usage: fitness-check.sh <lane> [pre]}"
MODE="${2:-post}"
FAIL_LOG="${FITNESS_FAIL_LOG:-$LOOPS/FAILURES.md}"

verdict() { # $1 = PASS|DRY|FAIL|NO-PROGRESS, $2 = reason (single line)
  echo "FITNESS $LANE $1: $2"
  case "$1" in
    FAIL|NO-PROGRESS)
      {
        printf '\n## %s | %s | %s\n' "$(date -I)" "$LANE" "$1"
        printf -- '- verifier_cause: %s\n' "$2"
        printf -- '- causal_mechanism: UNTRIAGED\n'
        printf -- '- abstract_pattern: UNTRIAGED\n'
      } >> "$FAIL_LOG"
      exit 1;;
    *) exit 0;;
  esac
}

fresh() { [ -f "$1" ] && [ -n "$(find "$1" -mtime -"$2" 2>/dev/null)" ]; }

case "$LANE" in
  estate-audit)
    T="$LOOPS/estate-audit/TRIAGE.md"
    fresh "$T" 8 || verdict FAIL "TRIAGE.md missing or older than 8 days"
    SECRETS="$(find "$ROOT" -maxdepth 1 -type f \( -iname '*key*' -o -iname '*token*' -o -iname '*secret*' -o -iname '*credential*' -o -name '.env' \) 2>/dev/null | tr '\n' ' ')"
    [ -z "$SECRETS" ] || verdict FAIL "secret-like plaintext at repo root: $SECRETS"
    verdict PASS "TRIAGE.md fresh, zero root secrets"
    ;;

  portfolio-scan)
    T="$LOOPS/portfolio-scan/TRIAGE.md"
    fresh "$T" 8 || verdict FAIL "TRIAGE.md missing or older than 8 days"
    if grep -qi 'DRY RUN' "$T"; then
      verdict DRY "DRY run recorded (allowed; lane escalates after 2 consecutive)"
    fi
    LINKS=$(grep -oE 'https?://' "$T" | wc -l)
    WHYNOW=$(grep -oi 'WHY-NOW' "$T" | wc -l)
    if [ "$LINKS" -ge 3 ] && [ "$WHYNOW" -ge 3 ]; then
      verdict PASS "3+ signals with source links ($LINKS) and WHY-NOW mechanisms ($WHYNOW)"
    fi
    verdict FAIL "TRIAGE.md malformed: $LINKS source links, $WHYNOW WHY-NOW mechanisms (need >=3 each, or DRY RUN)"
    ;;

  gpd-heartbeat)
    SJ="$ROOT/agent-statistical-mechanics/.gpd/state.json"
    PRE="$LOOPS/gpd-heartbeat/.fitness-pre"
    [ -f "$SJ" ] || { echo "FITNESS $LANE INFRA: state.json missing"; exit 2; }
    snap() {
      P=$(python3 -c "import json;print(json.load(open('$SJ'))['position']['progress_percent'])" 2>/dev/null || echo -1)
      C=$(grep -ow 'PASSED' "$SJ" | wc -l)
      echo "${P%%.*} $C"
    }
    if [ "$MODE" = pre ]; then
      snap > "$PRE"
      echo "FITNESS $LANE SNAPSHOT: $(cat "$PRE") (progress_percent PASSED-count)"
      exit 0
    fi
    [ -f "$PRE" ] || { echo "FITNESS $LANE INFRA: no pre-run snapshot"; exit 2; }
    read -r P0 C0 < "$PRE"
    read -r P1 C1 <<< "$(snap)"
    if [ "$P1" -gt "$P0" ] || [ "$C1" -gt "$C0" ]; then
      verdict PASS "progress $P0->$P1, PASSED claims $C0->$C1"
    fi
    verdict NO-PROGRESS "progress $P0->$P1, PASSED claims $C0->$C1 (charter: anything else = no-progress)"
    ;;

  cf-eval-heartbeat)
    HB="$LOOPS/cf-eval-heartbeat"
    SCORES=$(ls -td "$HB"/runs/*/scores.json 2>/dev/null | head -1)
    [ -n "$SCORES" ] || verdict FAIL "no runs/*/scores.json"
    fresh "$SCORES" 16 || verdict FAIL "scores.json older than 16 days: $SCORES"
    CHECK=$(python3 - "$SCORES" <<'PY'
import json, sys
p = sys.argv[1]
d = json.load(open(p))
cm = d.get("corpus_means") or {}
need = ("knowledge_novelty", "hard_to_vary", "derivation", "practicality")
missing = [k for k in need if k not in cm]
if missing:
    print("missing_means " + ",".join(missing)); sys.exit(1)
if "pipeline" not in d or "static" not in d["pipeline"]:
    print("missing pipeline.static"); sys.exit(1)
if d.get("insufficient_corpus"):
    print("DRY")
elif d.get("no_recurrent_weakness"):
    print("NOWEAK")
else:
    print("OK")
PY
)
    [ $? -eq 0 ] || verdict FAIL "scores.json malformed: $CHECK"
    if [ "$CHECK" = "DRY" ]; then
      verdict DRY "insufficient corpus (<2 topics); mechanical eval recorded"
    fi
    HIST="$HB/EVAL-HISTORY.md"
    fresh "$HIST" 16 || verdict FAIL "EVAL-HISTORY.md missing or older than 16 days"
    PB="$HB/PLAYBOOK.md"
    PR="$HB/PROPOSALS.md"
    if [ "$CHECK" != "NOWEAK" ]; then
      if ! fresh "$PB" 16 && ! fresh "$PR" 16; then
        verdict FAIL "PLAYBOOK.md and PROPOSALS.md both older than 16 days (no ACE update)"
      fi
    fi
    ids=$(grep -cE '^- id: ' "$PB" 2>/dev/null || echo 0)
    [ "$ids" -ge 1 ] || verdict FAIL "PLAYBOOK.md has no itemized ids"
    verdict PASS "scores $(basename "$(dirname "$SCORES")") composite recorded, playbook ids=$ids"
    ;;

  *)
    echo "FITNESS $LANE INFRA: unknown lane"; exit 2;;
esac
