# Content Factory loops

Two outer loops around the sequential Research → Analysis → Writing → Editing pipeline.

| Directory | What it is |
|---|---|
| `knowledge-architect/` | Cron production loop (discovery, production, monthly meta). Dual gates: editor ≥9.3, Codex ≥9.5 with a **pinned violation set**. |
| `cf-eval-heartbeat/` | Bi-weekly eval of the factory as a *knowledge engine*: explanation graphs, Deutsch queries, ACE playbook, bounded proposals. Does not unsuspend production or edit frozen evaluators. |

`fitness-check.sh` is the runner-owned fitness signal (not the LLM).
