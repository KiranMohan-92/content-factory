# Knowledge Architect Loop — Charter

> The self-evolving content loop for the Knowledge Architect channels
> (Substack: substack.com/@kiranmohan1 · YouTube: @KnowledgeArchitect-x2p · occasional LinkedIn).
> Created 2026-07-03. Extends the loop-charter template from `loops/*/CHARTER.md`.

## Purpose

Continuously discover, produce, and learn from **world-class explanatory content** on ONE theme:
*practical daily steps for knowledge workers adapting to the exponentially accelerating AI era* —
first-principles thinking, Deutschian hard-to-vary explanations, deep + simple + highest-reach ideas.

The loop creates **new knowledge**, not summaries: every piece must survive the Deutsch 5 tests
(hard-to-vary, mechanism, reach, rejectability, integration) and the Content Factory v2.2 dual gate.

## Canonical roots (resolves the divergent-tree hazard)

- **Article corpus (read/write outputs):** `/mnt/c/Users/kiran/myprojects/content-factory/outputs/`
- **Pipeline code, agents, rubric, lessons:** `/mnt/c/Users/kiran/myprojects/content-factory-production/`
- **Loop state (this directory):** `/mnt/c/Users/kiran/myprojects/loops/knowledge-architect/`

Never write article outputs under `content-factory-production/`; never edit agent prompts under
`content-factory/`.

## Lanes & cadence

| Lane | Cadence (cron) | Model | Budget | Job |
|---|---|---|---|---|
| **Discovery** | Tue & Fri 06:37 | default (top) | $5.00 | Refresh `BACKLOG.md`: score seed briefs + stubs + fresh signals; retire stale items |
| **Production** | Sun 06:07 | default (top) + routed subagents | $10.00 | Top backlog topic → full CF v2.2 pipeline → publish-ready kit |
| **Meta-review** | 1st of month 09:13 | sonnet | $3.00 | Correlate rubric scores vs `METRICS.md` reach; propose evaluator recalibration (human-gated) |

Frequency rationale: one published article+video per week is the compounding-consistency sweet spot
for an early-stage channel (3 subscribers → quality + regularity beat volume); twice-weekly discovery
keeps timely hooks fresh without burning budget; monthly meta-review is the slowest safe cadence for
evaluator mutation (Goodhart protection: the artifact must evolve faster than the evaluator).

## Worker invocation

Each lane = `claude -p "$(cat <LANE>-PROMPT.md)" --permission-mode acceptEdits --max-budget-usd <cap>`
behind a lockfile mutex (see `run-*.sh`). Fresh context every run; all cross-run memory lives in files.

**Model routing inside production:** researcher/analyzer subagents = sonnet; format specialists
(LinkedIn, YouTube SEO) = haiku; writer + editor = top model (writing quality is the utmost priority);
external checker = **Codex GPT-5.5** (`codex exec`, xhigh reasoning) — a different vendor, so the
grader is decorrelated from the writer. No OMC subagents in headless lanes (output-swallow bug);
plain subagents + file handoffs only, and every stage asserts its output file exists and is non-trivial.

## State artifacts (externalized state — invariant #2)

- `STATE.md` — run log, consecutive-failure counter, SUSPENDED flag, publish queue
- `BACKLOG.md` — scored topic candidates (schema inside)
- `QUALITY-BAR.md` — **pre-registered, frozen** fitness definition (changes only via approved proposal)
- `PROPOSALS.md` — self-improvement proposals awaiting gates (scaffold edits: codex-review gate;
  evaluator/rubric edits: HUMAN gate, never auto-applied)
- `METRICS.md` — per-piece reach data (views, subs, likes; human-logged or meta-review-scraped)
- Shared with Content Factory: `content-factory-production/LESSONS-LEARNED.md` (append-only failure→fix log),
  `content-factory-production/CONTENT-CONTEXT.md` (anti-duplication concept ledger)

## Fitness signal (executable — invariant #4)

A production run **passes** iff, for the chosen topic:
1. Code validators run for each stage artifact (`python3 -m content_factory.cli ... validate`);
   structural findings are advisory (one fix attempt, then recorded) — score/file gates are hard;
2. Editor gate ≥ **9.3** on the 7-dimension rubric (`agents/scoring-rubric.md`, Practical Utility 20%);
3. Codex Brutal Critic gate: attempt 1 score ≥ **9.5**, or attempts 2–3 all canonical
   violations resolved OR score ≥ 9.5 (PROP-002a pin protocol), JSON in `codex-feedback.md`
   (≤3 iterations);
4. Deutsch 5-test table present in `analysis.md` with all 5 explicitly argued;
5. `final/` contains: `article.md`, `linkedin-post.md`, `video/notebooklm-kit.md`;
6. `CONTENT-CONTEXT.md` updated + `LESSONS-LEARNED.md` retro entry appended + `STATE.md` run record written.

A discovery run passes iff `BACKLOG.md` holds ≥5 ready items, each with a one-sentence core claim,
mechanism sketch, timeliness hook, novelty check vs `CONTENT-CONTEXT.md`, and a composite score.

## Human gate (ABSOLUTE)

- The loop **never publishes outward**. Publishing (Substack/YouTube/LinkedIn) is always a human act;
  the loop delivers a publish-ready kit and a NotebookLM video kit (~2 min of human clicking).
- Evaluator changes (rubric weights, gate thresholds, QUALITY-BAR edits) require explicit human approval
  in `PROPOSALS.md`. Scaffold/agent-prompt edits may auto-apply ONLY after an approving `codex exec` review
  of the exact diff, and are logged in `STATE.md`.

## Stop conditions (fail closed — invariant #4 + cost as first-class gate)

- Budget cap breach → CLI hard-stops the run (`--max-budget-usd`); wall-clock `timeout` guards hangs;
  the RUNNER (not the LLM) appends a `RUNNER-FAIL` row to `STATE.md` on any infrastructure failure.
- 2 consecutive quality-failed production runs → `PRODUCTION-SUSPENDED` flag in `STATE.md`: production
  stops picking topics; discovery keeps running; human clears the flag. (`LOOP-SUSPENDED` = human-written
  full stop for all lanes. Infrastructure failures never count toward suspension.)
- 2 consecutive DRY discovery runs (nothing new worth adding) → flag `DISCOVERY-DRY` in `STATE.md` for human.
- Atomic lock (`.lock.d`, 6h stale-TTL) → overlapping runs skip cleanly; crashed locks self-clear.

## Kill condition (the Deutschian falsifier)

If after **8 loop-produced published pieces** the channel shows flat subscriber/view trend in `METRICS.md`
AND the user judges no qualitative compounding (better ideas, faster production, richer backlog),
the loop abstraction is wrong for this goal → retire the loop and redesign rather than tune parameters.

## Self-improvement mechanism (Ralph_1 → gated Ralph_2)

Every production run ends with a retro that may emit **at most one** proposal:
- *Scaffold class* (agent prompt wording, stage ordering, kit format) → auto-apply after codex diff review.
- *Evaluator class* (rubric, thresholds, QUALITY-BAR, this charter) → `PROPOSALS.md`, human-gated.
Monthly meta-review closes the outer loop: internal scores vs real-world reach → recalibration proposals.
This mirrors the v2.0→v2.2 evaluator-hardening history (the 2.9-point internal/external gap fix) as a
*standing mechanism* instead of a one-off intervention.

## Invariant mapping (why each part exists — hard-to-vary check)

1. **Persistence** = cron (remove → one-shot, P≈pⁿ collapse)
2. **Externalized state** = the files above (remove → runs don't compound)
3. **Fresh context** = `claude -p` per run, bounded reads (remove → context rot / agent psychosis)
4. **Executable fitness** = validators + dual gates + codex JSON verdict (remove → false completion)
Every other component is load-bearing against a named failure mode: lockfile→overlap, budget→runaway,
suspend→thrash, human gate→outward-risk, proposal gating→Goodhart, ledger→duplication, retro→re-derivation.
