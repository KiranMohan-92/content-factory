# Explanation graph schema

Knowledge is a graph. The article is a readable projection. Graph engineering
here means four stages (extract → resolve → assemble with provenance → query),
not "add more agents."

## Why a graph (load-bearing, not decoration)

Deutsch's five tests are *queries* if the explanation is typed:

| Test | Query |
|---|---|
| Hard-to-vary | `varies` edges from a conjecture whose `breaks=true` dominate `breaks=false` |
| Mechanism | conjecture `-derives→` mechanism node with a causal chain |
| Reach | mechanism has predictions outside the original problem node |
| Rejectability | conjecture `-predicts→` a falsifier node |
| Integration | conjecture links to nodes already in the corpus graph |
| Practicality | strategy nodes with `time_cost` + `first_signal`, path from mechanism |
| Novelty | winner conjecture is not a restatement of a CONTENT-CONTEXT concept |

If these stay as prose tables in `analysis.md`, they cannot fail independently
of the writer. The graph is the independent object.

## Node types

`problem` · `conjecture` · `mechanism` · `strategy` · `prediction` · `substitution`

## Edge types

`derives` · `varies` · `implements` · `predicts` · `criticizes`

## Agent graph of this heartbeat (Tessera: anatomy → dataflow → feedback)

```
extract (mechanical) → score (mechanical) → reflect (LLM)
                                          → curate PLAYBOOK (incremental ids)
                                          → propose (bounded, typed)
```

Shared state is files, not chat. Feedback is the playbook injected into the
next production run (scaffold-class proposal) — a cycle around a frozen core.

## Artifact

Per topic, the long-term contract (not yet emitted by v2.2) is
`outputs/<slug>/explanation_graph.json`. Until production emits it, this
heartbeat extracts one into `runs/<date>/graphs/<slug>.json`.
