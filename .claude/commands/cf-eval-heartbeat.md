---
description: Run the bi-weekly content-factory knowledge-fitness heartbeat
argument-hint: [--mechanical-only]
---

# Content Factory knowledge-fitness heartbeat

Eval Content Factory v2 as a knowledge engine (new hard-to-vary explanations +
practical strategies), not as a prose factory. Loop dir:
`loops/cf-eval-heartbeat/`.

## Task

If `$ARGUMENTS` contains `--mechanical-only`:

```bash
python3 loops/cf-eval-heartbeat/evals/run_eval.py --out loops/cf-eval-heartbeat/runs/$(date +%F)
python3 -m pytest loops/cf-eval-heartbeat/tests -q
```

Then show `runs/<date>/summary.md` and stop. Do not edit prompts.

Otherwise run the full heartbeat:

```bash
loops/cf-eval-heartbeat/run.sh
```

Then report: mechanical corpus means, pipeline.static reasons, HEARTBEAT.md
verdict if present, and any new PROPOSALS.md items. Do not apply proposals.
Do not unsuspend knowledge-architect production.

Read CHARTER.md if the user asks why this exists; do not invent a second eval
stack.
