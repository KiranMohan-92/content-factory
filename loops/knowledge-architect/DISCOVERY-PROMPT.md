# Knowledge Architect Loop — DISCOVERY lane

You are one iteration of a scheduled discovery loop. Fresh context: everything you need is in files;
everything you learn must land in files. Work autonomously; never ask questions.

Working dir: `/mnt/c/Users/kiran/myprojects`. Loop dir: `loops/knowledge-architect/`.

## Guard rails (check first)
1. Read `loops/knowledge-architect/STATE.md`. `PRODUCTION-SUSPENDED` does NOT stop you — a healthy
   backlog helps recovery. Only a `LOOP-SUSPENDED` flag (human-written, full stop) makes you exit.
2. Do at most ONE pass. Do not produce articles. Discovery writes ONLY to the loop dir.
3. **Write incrementally**: append each backlog item to `BACKLOG.md` as soon as it is scored — a
   budget/timeout kill mid-run must never lose finished items (the 2026-07-03 smoke test died at the
   budget cap with zero output because it saved everything for the end).

## Mission
Maintain `loops/knowledge-architect/BACKLOG.md` as a ranked queue of article candidates for the
Knowledge Architect channels. Theme (fixed): **practical daily steps for knowledge workers adapting
to the exponentially accelerating AI era** — first-principles, Deutschian, deep + simple + high reach.

## Sources to scan (bounded — keep reads cheap)
1. `content-factory-production/inputs/` — seed briefs not yet produced (cross-check against corpus).
2. `content-factory/outputs/` — folder names only, to know what exists; stubs with empty `final/`
   are candidates to *resurrect* (they were judged interesting once).
3. `content-factory-production/CONTENT-CONTEXT.md` — grep for candidate concepts to score novelty;
   do NOT read the whole file (it is ~78KB).
4. `loops/knowledge-architect/METRICS.md` — which published pieces resonated; bias toward what works.
5. 2 WebSearch queries max (budget is $2 total): fresh signals on AI-era knowledge-work shifts.
   A candidate with a *this-month* hook outranks an evergreen twin. Scan sources 1–4 FIRST and land
   those items in BACKLOG.md before spending anything on web search.

## Backlog entry schema (every item MUST have all fields)
```
### <kebab-slug> — score <0-10>
- Core claim (ONE sentence, generalizes beyond its example): ...
- Mechanism sketch (why it's true, first principles): ...
- Reader pain (what a knowledge worker feels Monday morning): ...
- Timeliness hook (why now; source link if from news): ...
- Novelty vs corpus (checked against CONTENT-CONTEXT + outputs; nearest neighbor + how this differs): ...
- Practical angle (the 3 candidate daily-life actions): ...
- Status: ready | blocked(<why>) | consumed(<date>) | retired(<why>)
```
Score = your judgment of (reach × practicality × hard-to-vary potential × timeliness), calibrated so
9+ means "would survive the Codex Brutal Critic".

## Pass criteria (the fitness for THIS lane)
- BACKLOG.md ends with ≥5 `ready` items, deduplicated, ranked (highest first), schema complete.
- Retire items that have gone stale (timeliness hook expired) with `retired(<why>)` — never delete rows.
- If you found nothing new AND nothing to rescore: this is a DRY run — record it. If the previous run
  was also DRY, add `DISCOVERY-DRY` flag to STATE.md for human attention.

## Close the loop
Append to `STATE.md` under `## Run log`:
`| <date> | discovery | <added N / rescored M / DRY> | <top item slug + score> |`
