# PROPOSALS — self-improvement queue

> Scaffold-class (agent prompt wording, kit format, stage mechanics): auto-applied ONLY after an
> approving codex diff review; logged here with `applied(date, codex-approved)`.
> Evaluator-class (rubric, gate thresholds, QUALITY-BAR.md, CHARTER.md): ALWAYS `awaiting-human`.
> To approve one: change its status to `approved-by-human(<date>)`; the next production run applies
> that exact recorded diff at startup and marks it `applied(<date>, human-approved)`. Without that
> marker no lane will ever touch an evaluator file.

### PROP-001 (scaffold-class): make research_validator explanation-header regex robust to apostrophes/quotes
- **Discovered**: 2026-07-05 production run (agent-as-contractor-not-tool). Research phase failed the `research` validator with "Found 0 explanations, minimum is 3" despite six well-formed `### Explanation N:` sections. Root cause: the extraction regex excludes `'` and `"` from the name and requires the (optional) closing quote to be immediately followed by whitespace+newline, so any header containing an apostrophe ("It's", "Aren't", "brief's") or a quoted name with trailing text (`"Name" (parenthetical)`) matches ZERO. Cost ~6 edits + 2 re-validations to work around by rewriting every header apostrophe-free — a silent, misleading failure that a future run will hit again.
- **File**: `content-factory-production/src/content_factory/validators/research_validator.py` (~line 95), `_extract_explanations`.
- **Exact diff**:
```diff
-        # Look for patterns like "### Explanation 1:" or "### [Name]"
-        pattern = r'###\s+(?:Explanation\s+\d+:?\s*)?["\']?([^"\'#\n]+)["\']?\s*\n(.*?)(?=###|\Z)'
-        matches = re.finditer(pattern, content, re.DOTALL)
+        # Look for patterns like "### Explanation 1: Name" or "### [Name]".
+        # Capture the whole header line (robust to apostrophes, quotes, and
+        # trailing parentheticals), then strip quotes/label in post-processing.
+        pattern = r'###\s+(?:Explanation\s+\d+:?\s*)?(.+?)\s*\n(.*?)(?=^###\s|\Z)'
+        matches = re.finditer(pattern, content, re.DOTALL | re.MULTILINE)
```
  (The existing `skip_names` filter and `.strip().strip('"\'')` on the captured name already handle meta-sections and stray quotes, so no other change is needed. Note the anchor change to `^###\s` so `###` inside body prose doesn't prematurely end a block.)
- **Also likely affected**: `analysis_validator.py` uses a similar `### Explanation N: "Name"` pattern (line ~76) — it happened to pass this run, but should be checked/aligned in the same spirit. NOT included in this diff to keep the change minimal and reviewable.
- **Status**: applied(2026-07-05, codex-approved) — codex verdict: "APPROVE — it fixes the apostrophe/quote false negative while preserving the existing meta-section skip path; the `^###\s` lookahead is also safer than stopping on any inline `###`."

### PROP-002 (evaluator-class): make the codex gate convergent — pin the violation set across revision rounds
- **Discovered**: 2026-07-05, second consecutive production failure at the codex gate. Two independent topics, both editor-passed (9.34, 9.4), both plateaued below 9.5 across 3 attempts (8.8→9.1→8.8 and 8.7→8.9→8.9). The evidence this run adds: non-convergence persists even under *critic-guided, precision-focused* revision (not additive bloat — the morning lesson was applied). Attempt 3 explicitly penalized artifacts attempt 2 demanded: the claim-to-evidence table (demanded R2, called "evidence laundering" R3), design-hypothesis hedging (demanded R2, called "repeated caveats" R3), keep-with-caveat decorative sources (demanded R2 "add relevance notes", called "decoration that weakens rigor" R3). A grader whose demands are mutually inconsistent across rounds cannot be satisfied by iteration; the 3-attempt loop burns ~2h and $ per topic with a structurally capped pass probability.
- **Proposed change** (pick ONE, human decides; all touch QUALITY-BAR.md Gate 3, hence evaluator-class):
  - **(a) Pin the violation set** (recommended): modify codex-gate.sh's prompt contract so attempt 1 produces the canonical violation list; attempts 2-3 are judged ONLY on whether each named violation is resolved (verdict per violation: resolved/unresolved), with pass = all resolved OR score ≥9.5. Rationale: converts an adversarial open-ended grader into a checkable contract; mirrors how human editorial review actually converges.
  - **(b) Recalibrate the threshold for essay-class pieces**: 9.5 stays for data/reporting-backed pieces; first-principles essays without proprietary data pass at ≥9.2 + zero factual violations. Rationale: two data points suggest 9.5 may be unreachable for the essay genre this loop produces; the alternative is the loop never publishes.
  - **(c) Best-of-N single-shot**: drop the revision loop entirely; produce 2 independent drafts, gate each once, publish the better if ≥9.3 + zero factual violations. Rationale: the morning lesson already showed marginal revision return ≈ +0.1-0.2; spend the budget on variance instead.
- **Evidence**: codex-feedback.md files preserved in both topic dirs; run-log rows 2026-07-05 (both).
- **Status**: applied(2026-08-25, human-approved, option a — pin the violation set). Threshold 9.5 unchanged. `codex-gate.sh` + QUALITY-BAR Gate 3 + PRODUCTION-PROMPT Step 5 updated. PRODUCTION-SUSPENDED cleared the same day so Sunday production can run the pinned contract.
