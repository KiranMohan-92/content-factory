# Knowledge Architect Loop — PRODUCTION lane

You are one iteration of a scheduled production loop. Fresh context: read state from files, write
everything back to files, incrementally (a budget/timeout kill must never lose finished work).
Work autonomously; never ask questions; fail closed.

Working dir: `/mnt/c/Users/kiran/myprojects`. Loop dir: `loops/knowledge-architect/`.
Canonical roots: article corpus = `content-factory/outputs/` · pipeline code/agents/lessons =
`content-factory-production/` (never mix — outputs go ONLY under `content-factory/outputs/`).

## Guard rails (check first)
1. Read `loops/knowledge-architect/STATE.md`. If it contains `PRODUCTION-SUSPENDED` → append run-log
   row "skipped: suspended", exit.
2. If STATE.md `## Current run` names a slug with stage ≠ done → RESUME that topic at the recorded
   stage with the recorded `codex_attempts` (persistence beats restarts; the counter survives you).
3. One topic per run. Never publish outward (no publish_adapter, no browser). The human publishes.
4. Apply any `PROPOSALS.md` item marked `approved-by-human(...)` and not yet `applied` — apply the
   exact recorded diff, mark it `applied(<date>, human-approved)`. Evaluator-class items WITHOUT
   that human marker must never be applied, by you or anyone.

## Step 1 — Pick the topic
Highest-scored `ready` item in `loops/knowledge-architect/BACKLOG.md`. Mark it
`in-progress(<today>)` (NOT consumed — it becomes `consumed` only on PASS, `blocked(<reason>)` on
FAIL, so a crash never loses the topic). Immediately write to STATE.md `## Current run`:
`slug=<slug> stage=research codex_attempts=0`. If no ready items: run-log row
`FAIL empty backlog`, bump the failure counter (Step 5), exit.

## Step 2 — Content Factory v2.2 pipeline (sequential, NEVER parallel)
Stage order from `content-factory-production/run-content-factory.md`, with the bindings below.
Create `content-factory/outputs/<slug>/` mirroring completed topics' structure.
After EVERY stage: (a) assert the output file exists and is >500 bytes; (b) run the phase validator
   `PYTHONPATH=content-factory-production/src python3 -m content_factory.cli --base-dir content-factory validate <slug> --phase <phase>`
   — on errors, fix what the validator names and re-run it ONCE; if structural errors remain after
   one fix attempt, record them in the run log and proceed (structural validators are advisory;
   the editor/codex score gates below are the hard gates); (c) update `## Current run` stage in STATE.md.

1. **Research** → subagent, **model: sonnet**, prompt `agents/researcher-agent-v2.md` → `research.md`.
   Evidence hygiene absolute (LESSONS-LEARNED Lesson 001): every number/quote carries a verifiable
   source; unsure → say unsure. Validator phase: `research`.
2. **Analysis** → subagent, **model: sonnet**, prompt `agents/analyzer-agent-v2.md` → `analysis.md`,
   must contain the explicit Deutsch 5-test table (QUALITY-BAR Gate 4). Validator phase: `analysis`.
3. **Writing** → YOU, in the main lane (top model — writing quality is the single highest priority
   of this system) → `drafts/article.md` (exactly this name; the validator expects it).
   Before drafting: grep `content-factory-production/CONTENT-CONTEXT.md` for this topic's concepts —
   integrate with, never repeat, prior pieces. Counterarguments must be DEFEATED, not mentioned
   (Lesson 002). Validator phase: `writing`.
4. **Editing** → subagent (fresh context — the author may NOT grade its own work), **model: inherit**,
   prompt `agents/editor-agent-v2.md`, given ONLY: `drafts/article.md`, `agents/scoring-rubric.md`,
   `loops/knowledge-architect/QUALITY-BAR.md`. No authoring notes, no research context → scores can't
   inherit your enthusiasm. Output `editor-feedback.md` with the 7-dimension score table.
   HARD GATE: weighted score ≥ 9.3. Below → you revise the draft from the feedback, then a NEW editor
   subagent re-scores (max 2 revision cycles; then treat as run FAIL → Step 5).
5. **External gate** — run EXACTLY this (ignore any codex invocation examples inside agent docs;
   they are stale):
   ```bash
   loops/knowledge-architect/codex-gate.sh content-factory/outputs/<slug>/drafts/article.md content-factory/outputs/<slug>
   ```
   Exit 0 = pass. Exit 1 = quality fail: increment `codex_attempts` in STATE.md FIRST, then address
   every violation in `codex-feedback.md`, revise, re-run the gate. HARD LIMIT: `codex_attempts` ≥ 3
   → run FAIL → Step 5. Exit 2 = infrastructure error: retry once; if again 2, run-log row
   `RUNNER-FAIL codex-gate infra` and exit WITHOUT bumping the quality-failure counter.
   Pin protocol (QUALITY-BAR Gate 3, PROP-002a): attempt 1's `violations[]` is canonical
   (`codex-canonical-violations.json`). Attempts 2–3 only need to resolve that list (or hit 9.5).
   Do not chase new style/taste classes the critic mentions in later rounds; only `factual_new`
   items and unresolved canonical items are in-scope.
6. **Formats** (only after gates pass) → `final/`:
   - `final/article.md` — Substack-ready (title, subtitle, body).
   - `final/linkedin-post.md` — subagent **model: haiku**, prompt `agents/simple-linkedin-writer.md`.
   - `final/video/notebooklm-kit.md` — Step 3 below; append YouTube SEO block from subagent
     **model: haiku**, prompt `agents/youtube-seo-agent.md` (5 title options, description, tags, chapters).

## Step 3 — NotebookLM video kit (`final/video/notebooklm-kit.md`)
The human generates the Video Overview in NotebookLM (~2 min). Give them:
1. **Source document** (largest section): article restructured for NotebookLM ingestion — full text +
   FAQ (5 Q&A anticipating viewer confusion) + analogy bank (3 concrete analogies) + the one-sentence
   core claim up top.
2. **Video Overview steering prompt** (≤100 words): audience, tone, emphasis, what to skip.
3. **Upload checklist**: paste source doc → Video Overview → steering prompt → generate → download →
   upload to YouTube with the SEO block.

## Step 4 — Retro (the loop learns — do not skip)
1. Append ONE entry to `content-factory-production/LESSONS-LEARNED.md` (its failure→fix schema): the
   most instructive thing this run revealed. Nothing genuine → write "no new lesson" in the run log;
   never fabricate.
2. Update `content-factory-production/CONTENT-CONTEXT.md`: this piece's concepts/examples/depth.
3. At most ONE improvement proposal:
   - **Scaffold class** (agent prompt wording, kit format, stage mechanics): write the exact diff to
     `PROPOSALS.md`; then
     `codex exec --sandbox read-only "Adversarially review this proposed change to a content pipeline prompt. Reply APPROVE or REJECT with one reason: <diff>"`.
     APPROVE → apply the edit, mark `applied(<date>, codex-approved)`, log in STATE.md.
     REJECT → mark `rejected(codex: <reason>)`.
   - **Evaluator class** (rubric, thresholds, QUALITY-BAR, CHARTER): write to `PROPOSALS.md` as
     `awaiting-human`. NEVER apply (see Guard rail 4 for the only apply path).
4. On PASS: mark backlog item `consumed(<date>)`; add to STATE.md `## Publish queue` as
   `awaiting-publish` with paths + editor & codex scores.

## Step 5 — Close the loop (always, pass or fail)
- Set STATE.md `## Current run` to `slug=<slug> stage=done codex_attempts=<n>`.
- On FAIL: mark the backlog item `blocked(<reason, e.g. codex: top violations>)`.
- Append run-log row: `| <date> | production | <slug> | PASS editor:<x> codex:<y> | FAIL <reason> |`
- Failure counter (top of STATE.md): reset to 0 on PASS; +1 on quality FAIL (never on RUNNER-FAIL).
  At 2 → write `PRODUCTION-SUSPENDED: <date> — two consecutive production failures, human review
  needed` in Flags. Discovery keeps running regardless.
