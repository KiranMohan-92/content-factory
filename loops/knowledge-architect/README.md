# Knowledge Architect Loop — Operating Manual

A self-evolving content loop: discovers topics, produces dual-gated articles + video kits for your
Substack/YouTube/LinkedIn, and improves its own pipeline from every run. Design: `CHARTER.md`.

## Your weekly rhythm (~30 min total)

**Sunday morning** — production ran at 06:07. Check:
1. `STATE.md` publish queue → open `content-factory/outputs/<slug>/final/`.
2. Read `article.md`. You are the last gate — publish only if YOU would sign it.
3. Publish to Substack (paste, or ask Claude to run the publish adapter with dry-run preflight).
4. Video (~2 min): open `final/video/notebooklm-kit.md` → paste the source document into a new
   NotebookLM notebook → Video Overview → paste the steering prompt → generate → download →
   upload to YouTube with the SEO block from the kit.
5. LinkedIn (optional): `final/linkedin-post.md`.
6. Log a row in `METRICS.md` (rough numbers are fine — this is how the loop learns what works).

**Any time** — glance at `PROPOSALS.md`. Items marked `awaiting-human` are the loop asking to change
its own quality bar; approve by editing status to `approved-by-human(<date>)`, or ignore them.

## Schedule (crontab)
| When | Lane | Cap | Timeout |
|---|---|---|---|
| Tue & Fri 06:37 | discovery (top model) | $5 | 40 min |
| Sun 06:07 | production (top model + routed subagents, codex GPT-5.5 gate via `codex-gate.sh`) | $10 | 3 h |
| 1st of month 09:13 | meta-review (sonnet) | $3 | 1 h |

≈ $21/week worst case (caps, not typical spend). WSL note: runs only fire if the machine is on at fire time; a missed run simply waits
for the next slot (the loop is stateless-per-run, so nothing breaks). Locking is atomic (`.lock.d`,
6h stale-TTL self-clear); infrastructure failures are logged to STATE.md by the runner itself.

## Manual triggers
```bash
loops/knowledge-architect/run-discovery.sh    # refresh backlog now
loops/knowledge-architect/run-production.sh   # produce next article now
loops/knowledge-architect/run-meta.sh         # run calibration review now
tail -f loops/knowledge-architect/run.log     # watch a run
```

## When it stops itself
- `PRODUCTION-SUSPENDED` in STATE.md = two consecutive quality failures. Read the run log +
  codex-feedback of the failed topic, fix the cause (or delete the flag line to retry). Discovery
  keeps running. Write `LOOP-SUSPENDED` yourself to stop everything.
- `DISCOVERY-DRY` = discovery found nothing twice — feed it a seed idea or widen its sources.
- Kill condition (in CHARTER.md): 8 published pieces with flat growth → the meta-review will tell you
  the loop design itself is falsified; redesign, don't tune.

## Sister loop (knowledge-fitness, not production)

`loops/cf-eval-heartbeat/` runs 1st/15th and scores whether this factory is
creating new knowledge (not just passing 9.3). It does not unsuspend production.

## Files
`CHARTER.md` design · `QUALITY-BAR.md` frozen fitness gates · `BACKLOG.md` topic queue ·
`STATE.md` run log + publish queue · `METRICS.md` reach ground truth · `PROPOSALS.md` self-improvement
queue · `*-PROMPT.md` lane instructions · `run-*.sh` + `lib-runner.sh` runners (atomic lock, timeout,
budget-capped) · `codex-gate.sh` the tamper-proof external quality gate.
Learning lives in `content-factory-production/LESSONS-LEARNED.md` + `CONTENT-CONTEXT.md` (shared with
Content Factory v2.2, so manual runs and loop runs compound into the same memory).
