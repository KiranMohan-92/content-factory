# PROPOSALS — content-factory knowledge-fitness heartbeat

Scaffold-class: auto-apply only after `codex exec` approves the exact diff.
Evaluator-class: `awaiting-human` until `approved-by-human(<date>)`.
Heartbeat writes proposals; it never applies them.

Seeded 2026-08-25 from the architecture audit (production suspended, self-graded
Deutsch tests, no novelty gate). First mechanical run will cite live scores.

### PROP-HB-001 (scaffold-class): emit explanation_graph.json from analyzer
- **Why:** Dimension B is currently a prose table the writer grades itself.
- **File:** `content-factory-production/agents/analyzer-agent-v2.md` OUTPUT CONTRACT
  plus a later code path in the orchestrator.
- **Exact insertion (prompt first):** after "Produces: analysis.md", add:
  `explanation_graph.json` matching `loops/cf-eval-heartbeat/GRAPH-SCHEMA.md`
  with problem, conjectures, substitutions (`breaks` bool), causal chain,
  falsifier, and winner_id.
- **Held-out validation:** next 2 topics have a parseable graph and heartbeat
  `hard_to_vary` mean does not drop more than 1.0 vs the previous snapshot.
- **Regression:** analysis.md 5-test sections still present (graph is additional).
- **Rollback:** revert the OUTPUT CONTRACT paragraph.
- **Status:** awaiting-codex

### PROP-HB-002 (scaffold-class): inject PLAYBOOK.md into production
- **Why:** ACE playbook does not affect articles until production reads it.
- **File:** `loops/knowledge-architect/PRODUCTION-PROMPT.md` Step 0 reads.
- **Exact insertion:** `Read loops/cf-eval-heartbeat/PLAYBOOK.md. Follow item
  texts as operational checks. Do not edit SYSTEM-FITNESS.md.`
- **Held-out validation:** next production run log mentions playbook ids S-004
  and S-005, and mechanical practicality on that slug ≥ 6.
- **Regression:** production still writes analysis.md / drafts/article.md.
- **Rollback:** delete the insertion.
- **Status:** awaiting-codex — blocked while PRODUCTION-SUSPENDED.

### PROP-HB-003 (evaluator-class): pin the critic violation set (alias of KA PROP-002)
- **Why:** two consecutive editor-pass / critic-fail runs (2026-07-05) froze
  the factory. A knowledge heartbeat cannot unsuspend a non-convergent grader.
- **File:** `loops/knowledge-architect/codex-gate.sh` + QUALITY-BAR Gate 3.
- **Change:** attempt 1 produces the canonical violation list; attempts 2–3
  judge only resolved/unresolved on that list. Pass = all resolved OR score ≥9.5.
- **Held-out validation:** next production topic either PASSES or fails on the
  *same* named violations across rounds (no new class in round 3).
- **Regression:** factual-violation automatic fail remains.
- **Rollback:** restore QUALITY-BAR Gate 3 text and gate script.
- **Status:** applied(2026-08-25, human-approved) — identical to knowledge-architect PROP-002(a). Do not re-propose.
