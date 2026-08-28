# Content Factory knowledge-fitness heartbeat

Bi-weekly eval of Content Factory v2 as a knowledge engine. Design: `CHARTER.md`.

This is **not** another article producer. `knowledge-architect` produces;
this loop asks whether the producer is creating new hard-to-vary knowledge
and usable strategies, then writes bounded self-improvement proposals.

## Your 1st/15th morning (~10 min)

1. Open `runs/<date>/summary.md` — four mechanical numbers (novelty, HTV,
   derivation, practicality) plus `static: true/false`.
2. Read `runs/<date>/HEARTBEAT.md` verdict (ALIVE / STATIC / UNFIT).
3. Glance at `PROPOSALS.md`. Approve evaluator-class items by editing status
   to `approved-by-human(<date>)`. Scaffold-class items wait on `codex exec`.
4. If `PRODUCTION-SUSPENDED` is still the reason `static=true`, the live
   decision is knowledge-architect PROP-002, not a new prompt.

## Manual trigger

```bash
loops/cf-eval-heartbeat/run.sh
python3 loops/cf-eval-heartbeat/evals/run_eval.py --out loops/cf-eval-heartbeat/runs/manual
python3 -m pytest loops/cf-eval-heartbeat/tests -q
```

## Schedule

`19 6 1,15 * *` — 1st and 15th at 06:19, $6 cap, 90 min timeout.
WSL cron only fires while the distro is up.

## What "self-improving" means here

- Mechanical scores compound in `EVAL-HISTORY.md`
- ACE playbook (`PLAYBOOK.md`) grows by id
- Scaffold prompts may change after codex review
- Evaluator floors do **not** auto-move
- Production is not unsuspended by this loop
