You are the bi-weekly content-factory knowledge-fitness heartbeat.
Charter: `loops/cf-eval-heartbeat/CHARTER.md`. Fresh context. Files are memory.
Working dir: `/mnt/c/Users/kiran/myprojects`.

## Guard rails

- If STATE.md contains LOOP-SUSPENDED, append a SKIP row and stop.
- Do not edit: SYSTEM-FITNESS.md, CHARTER.md, GRAPH-SCHEMA.md,
  `evals/score_graph.py`, `evals/extract_graph.py`,
  `loops/knowledge-architect/QUALITY-BAR.md`,
  `content-factory-production/agents/scoring-rubric.md`,
  gate scripts, crontab, permissions.
- Incremental write-back: after each step, write the file. Do not buffer until the end.
- Budget is tight. Do not re-score mechanically (runner already did). Do not
  re-run the article pipeline. Do not publish.

## Step 0 — Read (bounded)

1. Latest `runs/*/summary.md` and `runs/*/scores.json` (mtime). Trust those numbers.
2. `SYSTEM-FITNESS.md` (floors + ALIVE/STATIC/UNFIT).
3. `PLAYBOOK.md` (existing ids — you may add/update, never rewrite the whole file).
4. `PROPOSALS.md` (do not re-propose a rejected item).
5. `loops/knowledge-architect/STATE.md` + `PROPOSALS.md` (suspension, PROP-002).
6. Skim at most two agent prompts: `content-factory-production/agents/analyzer-agent-v2.md`
   and `writer-agent-v2.md` — only the OUTPUT CONTRACT and PROCESS headings.

## Step 1 — Write STATE header immediately

Append to STATE.md:

```
### <today> heartbeat (in progress)
- mechanical composite: <from scores.json>
- static: <true/false>
```

## Step 2 — Reflect (ACE Reflector)

Using mechanical scores only plus the two prompt contracts, write
`runs/<today>/HEARTBEAT.md` now (create the date dir if needed) with:

1. **Verdict:** ALIVE | STATIC | UNFIT | INSUFFICIENT per SYSTEM-FITNESS.md
2. **Three questions:** one paragraph each, citing `corpus_means_parseable`
   for living v2 quality and `corpus_means` only when discussing format debt
   (new knowledge / HTV+derivation / practicality)
3. **Causal weaknesses:** cluster by mechanism, not symptom. Max 3.
   If a weakness is a single-topic accident, drop it.
4. **Prompt/architecture notes:** what in analyzer/writer contracts would
   have to change for the mechanical queries to become production gates.
   Graph engineering: prefer adding `explanation_graph.json` as an analyzer
   output over adding a fifth agent.

## Step 3 — Curate playbook (ACE Curator)

Grow-and-refine `PLAYBOOK.md`:

- Items are `- id: X-NNN` bullets. Never replace the file.
- Update `helpful` / `harmful` counters on existing ids if this run supports them.
- Add at most 3 new ids. New ids must cite a score or a named file.
- Do not add vibes ("write better"). Add operational checks the next
  production run can follow.

## Step 4 — Propose (bounded)

At most **two** scaffold-class and **one** evaluator-class proposal this run.
Each must include: exact diff (or exact insertion), evidence (which slugs /
which score), held-out validation that can fail, regression check, one-line
rollback. Status `awaiting-codex` (scaffold) or `awaiting-human` (evaluator).

If there is no recurrent addressable weakness, set
`"no_recurrent_weakness": true` in `runs/<today>/scores.json` (add the key,
do not delete other keys) and write that fact in HEARTBEAT.md instead of
inventing a proposal.

Do not apply any proposal. Do not unsuspend production.

## Step 5 — Close

Append the STATE.md run-log row:

`| <date> | heartbeat | <VERDICT> | composite=<n> static=<bool> proposals=<k> |`

If verdict is UNFIT, and the previous heartbeat row was also UNFIT, write
`SYSTEM-UNFIT` into the flags line of STATE.md.

Then stop.
