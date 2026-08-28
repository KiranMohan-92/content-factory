# EVAL-HISTORY — statistical snapshots (appended by eval-stats.py)

> One row per eval run. Compare rows across prompt-hash changes: if a hash
> changed and pass-rate/scores dropped, the mutation regressed — revert it.
> Rates are cumulative over the full run log (small-n early on; judge trends, not single rows).

| date | prod runs | prod pass | prod editor μ | prod codex μ | disc runs | disc pass | PROD-PROMPT | DISC-PROMPT | QUALITY-BAR |
|---|---|---|---|---|---|---|---|---|---|
| 2026-07-05 | 1 | 0% | 9.34 | 9.10 | 2 | 100% | 4b2e62db | a262441e | 490bfab1 |
