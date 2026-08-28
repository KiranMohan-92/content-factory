# QUALITY-BAR — Pre-registered Fitness Definition (FROZEN 2026-07-03)

> Changes to this file require an approved evaluator-class proposal in `PROPOSALS.md` (human gate).
> Pre-registration exists so the loop cannot move its own goalposts (SpecBench lesson: 97% public /
> 0% held-out when the worker can touch the grader).
>
> Amendment 2026-08-25: Gate 3 pin-protocol via PROP-002(a), approved-by-human.
> Threshold 9.5 unchanged. Only the later-round *contract* changed.

## Gate 1 — Code validators (mechanical, tiered)
Run per stage: `PYTHONPATH=content-factory-production/src python3 -m content_factory.cli
--base-dir content-factory validate <slug> --phase <phase>`. Tiering (pre-registered 2026-07-03,
after observing that even strong legacy pieces fail strict section checks): **hard** = artifact
exists, editor score extractable, `drafts/article.md` naming; **advisory** = structural section
findings (one fix attempt, then recorded in the run log and proceed). No LLM judgment involved.

## Gate 2 — Editor (internal, ≥9.3)
7-dimension rubric from `content-factory-production/agents/scoring-rubric.md`:
Philosophical Accuracy 15% · Factual Accuracy 10% · Logical Soundness 15% · Clarity 15% ·
Engagement 15% · **Practical Utility 20%** · Intellectual Honesty 10%.
Calibration anchor: 9.5 = New Yorker / Wait But Why / Paul Graham / best of Deutsch.

## Gate 3 — Codex Brutal Critic (external, ≥9.5, decorrelated vendor)
`codex exec` (GPT-5.5, xhigh) with `content-factory-production/agents/codex-brutal-critic-agent.md`.
Must return a JSON verdict written to `codex-feedback.md`. Max 3 write→critique iterations.

**Attempt 1** produces the canonical `violations[]` list (also copied to
`codex-canonical-violations.json`). Pass = score ≥ 9.5.

**Attempts 2–3** judge ONLY whether each canonical violation is
`resolved` / `unresolved`. New style/taste/originality classes are logged and
do not fail. New *factual* errors (`factual_new`) still fail. Pass = all
canonical violations resolved OR score ≥ 9.5, and `factual_new` empty.

Then the topic returns to backlog with the critic's notes (fail closed).
This pin protocol is PROP-002(a) (2026-08-25): a moving violation set made
iteration structurally unsatisfiable.

## Gate 4 — Deutsch 5 tests (explicit, in analysis.md)
1. **Hard-to-vary**: substitute/delete each core claim — if the piece still "works", the claim was
   decoration; the final article may contain no decorative core claims.
2. **Mechanism**: every prescriptive step traces to a causal mechanism, never to authority or vibes.
3. **Reach**: the central idea is statable in ONE sentence that generalizes beyond its examples.
4. **Rejectability**: the piece names what evidence would prove it wrong.
5. **Integration**: connects to the existing corpus (via `CONTENT-CONTEXT.md`) without repeating it.

## Gate 5 — Practicality floor (theme-specific, non-negotiable)
≥3 concrete actions a knowledge worker can take **this week**, each with explicit time cost and
expected first signal of it working. "Be more curious" does not count; "block 25 min Friday to X,
you'll notice Y within two weeks" counts.

## Held-out check (evidence hygiene — Lesson 001)
Every quoted number, study, or quote must carry a source the critic can verify. Fabricated or
mischaracterized evidence = automatic fail regardless of scores.
