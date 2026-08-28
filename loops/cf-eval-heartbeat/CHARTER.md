# Loop Charter — cf-eval-heartbeat

Bi-weekly system eval of Content Factory v2 as a **knowledge engine**, not a
prose factory. Complements `loops/knowledge-architect/` (which produces articles)
and ` /harness-mine` (monthly, drafts-never-applies over FAILURES.md).

**Created:** 2026-08-25.

## Purpose

Answer three questions on a frozen rubric (`SYSTEM-FITNESS.md`):

1. Does the factory create **new knowledge** that did not exist in the corpus?
2. Are surviving explanations **hard-to-vary** and **logically derived**
   (mechanism → strategy), not asserted?
3. Are the strategies **practical** (time cost + first signal, this week)?

Then convert the answers into a **self-improving** loop: ACE playbook + bounded
proposals. The factory is currently static (production suspended 2026-07-05,
evaluator-class PROP-002 still awaiting-human, Deutsch tests self-graded).

## Cadence

| When | Worker | Cap | Timeout |
|---|---|---|---|
| 1st and 15th, 06:19 | `claude -p` after mechanical `run_eval.py` | $6.00 | 90 min |

Rationale: bi-weekly is fast enough to see prompt mutations land, slow enough
that the evaluator does not outrun the artifact (Goodhart protection). Monthly
meta-review stays on knowledge-architect for *reach* metrics; this heartbeat
owns *knowledge-fitness*.

## Worker invocation

`run.sh` is runner-owned:

1. Lock. Mechanical `evals/run_eval.py` writes `runs/<date>/scores.json`.
2. `claude -p PROMPT.md` interprets scores, updates PLAYBOOK, writes proposals.
3. `fitness-check.sh cf-eval-heartbeat` grades the *artifacts*, not the LLM.

Fresh context every run. Memory is files.

## State artifacts

- `STATE.md` — run log, SYSTEM-UNFIT / LOOP-SUSPENDED flags
- `SYSTEM-FITNESS.md` — **frozen** evaluator (human-gated)
- `GRAPH-SCHEMA.md` — explanation-graph contract
- `PLAYBOOK.md` — ACE itemized playbook (curator-owned, grow-and-refine)
- `PROPOSALS.md` — bounded diffs, scaffold vs evaluator class
- `EVAL-HISTORY.md` — mechanical time series
- `runs/<date>/` — scores, graphs, heartbeat write-up

Canonical corpus: `content-factory/outputs/`.
Canonical prompts/code: `content-factory-production/`.

## Fitness signal (executable — invariant #4)

A run **passes** iff all of:

1. `runs/<today-or-latest>/scores.json` exists and contains `corpus_means` for
   the four dimensions plus `pipeline.static`
2. `EVAL-HISTORY.md` has a row dated today
3. `STATE.md` has a run-log row dated today
4. Either `PLAYBOOK.md` gained/updated an itemized `id:` row, or `PROPOSALS.md`
   gained a proposal, or scores.json records `no_recurrent_weakness: true`
5. The LLM did **not** edit SYSTEM-FITNESS.md, score_graph.py, QUALITY-BAR.md,
   scoring-rubric.md, or this charter

INSUFFICIENT corpus (<2 topics) is a DRY pass, not a quality fail.

## Human gate (ABSOLUTE)

- Evaluator-class (floors, weights, SYSTEM-FITNESS, QUALITY-BAR, rubric):
  `awaiting-human` forever until status is `approved-by-human(<date>)`.
- Scaffold-class (prompt wording, playbook injection, graph emission in
  analyzer): auto-apply only after an approving `codex exec` review of the
  exact diff, same rule as knowledge-architect.
- This loop never publishes articles and never unsuspends production by itself.

## Stop conditions

- Budget/timeout → runner writes RUNNER-FAIL, does not count as quality fail
- 2 consecutive quality fails → `LOOP-SUSPENDED` (heartbeat only)
- 2 consecutive SYSTEM-UNFIT → human redesign of the factory, not more prompts
- Lock `.lock.d`, 6h stale-TTL

## Self-improvement architecture (why this, not the nearest alternative)

| Pattern (2026) | What we take | What we do not |
|---|---|---|
| **ACE** (Zhang 2025) | Generator / Reflector / Curator; itemized playbook; never full-blob rewrite | Weight updates |
| **Self-Harness** (Zhang 2026 / Weng) | Weakness mining by causal mechanism; bounded editable surface; evaluator outside the loop | Editing gate scripts |
| **Ralph** | Persistence, files, fresh context, executable fitness | Treating "article exists" as done |
| **Graph engineering** | Typed explanation graph + queries; agent graph with deterministic spine | LangGraph for its own sake; extra agent roles with no new query |
| **GEPA / Promptbreeder** | Prompt mutation as search | Population search this cadence cannot afford |
| **AlphaEvolve EVOLVE-BLOCK** | Named editable regions | Rewriting the scorer |

Locus of mutability: **Ralph_1** (prompts/playbook) auto after codex review;
**Ralph_2** (evaluator) human-gated. Domain stays the factory's (not Ralph_3).

Nearest alternative rejected: "just unsuspend production and hope 9.3 is
knowledge." 9.3 measures editorial quality of prose. These four numbers
measure whether new explanations exist.

## Invariant mapping

1. Persistence = cron 1st/15th (remove → one-shot)
2. Externalized state = files above (remove → scores don't compound)
3. Fresh context = `claude -p` (remove → agent psychosis on the corpus)
4. Executable fitness = `run_eval.py` + `fitness-check.sh` (remove → self-grade)
