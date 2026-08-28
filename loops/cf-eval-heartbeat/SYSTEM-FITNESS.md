# SYSTEM-FITNESS — frozen evaluator for the content-factory heartbeat

> Changes to this file require an approved evaluator-class proposal in `PROPOSALS.md`
> (human gate). The heartbeat LLM may not edit this file. The runner scores the
> four article dimensions in `evals/score_graph.py`; this document is the
> *system* rubric the LLM applies to prompts + architecture.

Created 2026-08-25. Purpose of Content Factory v2: **create new knowledge** —
hard-to-vary explanations derived from competing views — and turn the surviving
explanation into **practical strategies a knowledge worker can run this week**.

## Dimension A — Knowledge creation (not summary)

The pipeline is fit for purpose iff a produced piece adds a conjecture that
was not already in `CONTENT-CONTEXT.md` and is not a Deutsch-framework remix
with new examples.

**Pass (system):** analyzer output contract requires a winner conjecture
stated in one sentence, a novelty check against CONTENT-CONTEXT that can
*fail*, and a named falsifier. Mechanical `knowledge_novelty` corpus mean ≥ 6.

**Fail:** CONTENT-CONTEXT is only an anti-repetition ledger of *explained*
concepts; nothing gates *created* knowledge. Winner can restate "hard-to-vary
explanations" and still clear editor 9.3.

## Dimension B — Hard-to-vary + logical derivation

Deutsch tests must be *executable* on a graph, not self-reported in prose.

**Pass (system):** analysis emits `explanation_graph.json` (see GRAPH-SCHEMA.md).
HTV = documented substitutions that *break*. Derivation = every strategy node
has a path from the winner mechanism. Independent scorer (this heartbeat)
computes both. Mechanical `hard_to_vary` mean ≥ 7 and `derivation` mean ≥ 6.

**Fail:** analyzer writes "Hard-to-Vary: PASS" in the same pass that invents
the explanation. Writer strategies can float free of the causal chain.

## Dimension C — Practical usable strategies

**Pass (system):** ≥3 strategies, each with time cost and a first signal the
reader can observe within two weeks. Writer validator enforces fields, not
vibes. Mechanical `practicality` mean ≥ 7.

**Fail:** "be more curious" / "think about X" survives. Practical Utility is
20% of the editor rubric but is LLM-graded, not field-checked.

## Dimension D — Self-improvement is alive

**Pass (system):** at least one scaffold-class mutation applied in the last
60 days, OR an awaiting-human proposal that a human has accepted/rejected
(not just parked). Production not suspended. ACE playbook (`PLAYBOOK.md`)
has itemized ids and is injected into production prompts.

**Fail:** PRODUCTION-SUSPENDED with PROP-002 awaiting-human for weeks;
prompts on disk unchanged; meta-review never scores whether internal
9.3 predicts new knowledge.

## Composite (heartbeat, not publish gate)

Article-level composite is the weighted mean in `score_graph.py`
(novelty 30 / HTV 25 / derivation 20 / practicality 25).

System-level verdict:
- `ALIVE` — D pass AND A–C mechanical means meet floors
- `STATIC` — D fail (loop is not evolving, regardless of article quality)
- `UNFIT` — A, B, or C corpus mean below floor on ≥2 consecutive heartbeats
- `INSUFFICIENT` — fewer than 2 scorable topics

UNFIT for two consecutive heartbeats → write `SYSTEM-UNFIT` in STATE.md
(human redesign, not parameter tuning). This is the Deutschian falsifier
for the factory-as-knowledge-engine claim.

## Held out (never optimized by the heartbeat)

- This file
- `evals/score_graph.py` weights and floors
- `content-factory-production/agents/scoring-rubric.md` thresholds
- `loops/knowledge-architect/QUALITY-BAR.md`
- Gate scripts, crontab, permissions

An optimizer that can rewrite its own floors is Goodhart with a shell.
