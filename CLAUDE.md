# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

---

## Project Overview

**David Deutsch Content Factory** - A systematic content production system that applies David Deutsch's epistemological framework (from *The Beginning of Infinity*) to analyze problems and create high-quality explanatory content.

**Core Principle**: Good explanations are hard-to-vary, mechanistic, and have reach. This system uses a sequential 5-agent workflow to identify, analyze, and communicate good explanations while systematically eliminating errors.

**SYSTEM VERSION: 2.3 (2026-11-29 Policy Override — Human Ownership Gate)**
- **2026-11-29 Override (supersedes all `CODEX ≥ 9.5` veto rules below)**: The automated `CODEX ≥ 9.5` publish veto is **permanently abolished**. Editor ≥ 9.3/10 (all 7 dimensions ≥ 9.0) is the sole automated score gate; external Codex critique (`codex-feedback.md`) is optional and strictly advisory. Final publication requires Kiran's own read and editorial agreement.
- **v2.0–v2.2 history**: Automated orchestrator, external verification pre-pass, bi-weekly knowledge-fitness heartbeat (`loops/cf-eval-heartbeat/`). Do not edit `SYSTEM-FITNESS.md` or `QUALITY-BAR.md` from inside a loop.

---

## Self-improvement loops

- Production loop: `loops/knowledge-architect/` — discovery / production / meta. Codex Gate 3 pins attempt-1 violations across later rounds.
- Knowledge-fitness heartbeat: `loops/cf-eval-heartbeat/` — mechanical graph scores on novelty, hard-to-vary, derivation, practicality. Command: `/cf-eval-heartbeat`.
- Fitness is runner-owned: `loops/fitness-check.sh`. The LLM does not grade its own run.

---

## Architecture

### Sequential Agent Workflow

The system uses **4 core agents in strict sequence**, followed by Kiran's human read & editorial ownership gate (the former 5th-stage automated `CODEX ≥ 9.5` publish veto was permanently abolished on 2026-11-29):

```
Research → Analysis → Writing → Editing (≥9.3, all dims ≥9.0) → Human Ownership Gate → Publication
```

**Why Sequential?** Each phase depends on the previous phase's output. This enables cumulative error correction through specialized criticism - the core mechanism for quality.

**Critical Rule**: Never skip phases or combine agents. The sequential structure is not arbitrary; it's constrained by dependencies.

### Agent Responsibilities

1. **Researcher Agent** (`/agents/researcher-agent-v2.md`)
   - Maps landscape of competing explanations (5-7 major views)
   - Gathers evidence for/against each
   - Identifies gaps, contradictions, patterns
   - **Output**: `research.md` with fair representation of all views

2. **Analyzer Agent** (`/agents/analyzer-agent-v2.md`)
   - Applies 5 Deutsch tests to each explanation:
     - Hard-to-Vary Test
     - Mechanism Test
     - Reach Test
     - Rejectability Test
     - Integration Test
   - Identifies or creates "good explanation"
   - **Output**: `analysis.md` with systematic evaluation and insights

3. **Writer Agent** (`/agents/writer-agent-v2.md`)
   - **FIRST**: Checks `/CONTENT-CONTEXT.md` for previously explained concepts
   - **Asks user** whether to repeat, reference, or skip previously explained concepts
   - Translates analysis into accessible content with **substantial counterarguments**
   - Creates drafts for multiple formats (article, thread, post, etc.)
   - Maintains philosophical rigor while optimizing for engagement
   - Uses **exploratory, non-preachy tone** (questions, not lectures)
   - **Output**: Format-specific draft files (`article.md`, `twitter-thread.md`, etc.)

4. **Editor Agent** (`/agents/editor-agent-v2.md`)
   - **AUTOMATED QUALITY GATE**: Minimum score 9.3/10 (all 7 dimensions ≥ 9.0), re-computed in code by `loops/content-gate.sh`
   - **7-pass deep review** (see `/agents/scoring-rubric.md`):
     - Philosophical accuracy (+ checks for repetition via CONTENT-CONTEXT.md)
     - Factual accuracy
     - Logical coherence (+ **verifies 2-3 strong counterarguments included**)
     - Clarity
     - Engagement
     - Format & style (+ **tone check: rejects preachy content**)
     - **Practical utility (20% of score)** - specific examples, actionable steps, immediate applicability
   - **Ruthlessly critical**: Be harsh, not encouraging; enforce excellence, not "good enough"
   - **Authority**: REJECT anything <9.3/10 (or any dimension <9.0), demand multiple revisions, send back to Analysis if needed
   - **WILL REJECT** if: score <9.3, preachy tone, insufficient counterarguments, vague advice, or unnecessary repetition
   - **Output**: `editor-feedback.md` with numerical scores
   - **Forward**: Content passing Editor ≥9.3 moves to Kiran's human read & editorial ownership pass before publication

5. **Optional Advisory Codex Critic** (`/agents/codex-brutal-critic-agent.md`) — **Advisory Only (Veto Abolished 2026-11-29)**
   - Optional external hostile review (`codex-feedback.md`) when explicitly requested or when `CONTENT_GATE_ADVISORY_CODEX=1` is set
   - Never blocks or vetoes publication; Kiran's own read and editorial agreement is the final publish gate

---

## Directory Structure

```
/content-factory/
├── CLAUDE.md                          # This file - start here
├── CONTENT-CONTEXT.md                 # Track explained concepts across topics (CHECK BEFORE WRITING)
├── HOW-THE-WORKFLOW-WORKS.md          # Deep explanation of the workflow
├── run-content-factory.md             # NEW: Orchestrator for automated workflow
│
├── deutsch-framework/                 # Epistemological framework reference
│   ├── epistemology.md               # Core principles
│   ├── explanations.md               # Good vs bad explanations
│   ├── problem-solving.md            # Problems inevitable/soluble
│   └── examples.md                   # Concrete applications
│
├── agents/                            # Agent instructions (read before invoking)
│   ├── researcher-agent-v2.md        # Hard-to-vary researcher (automated)
│   ├── analyzer-agent-v2.md          # Hard-to-vary analyzer (automated)
│   ├── writer-agent-v2.md            # Hard-to-vary writer (automated)
│   ├── editor-agent-v2.md            # Hard-to-vary editor (automated)
│   ├── codex-brutal-critic-agent.md  # NEW v2.2: CODEX CLI brutal critic (final gatekeeper)
│   ├── researcher-agent.md           # V1: Manual invocation (deprecated but available)
│   ├── analyzer-agent.md             # V1: Manual invocation (deprecated but available)
│   ├── writer-agent.md               # V1: Manual invocation (deprecated but available)
│   ├── editor-agent.md               # V1: Manual invocation (deprecated but available)
│   └── scoring-rubric.md             # World-class scoring system (9.5+ to publish via CODEX)
│
├── templates/                         # Output format templates
│   ├── article-template.md
│   ├── twitter-thread-template.md
│   ├── linkedin-post-template.md
│   ├── newsletter-template.md
│   ├── youtube-script-template.md
│   └── podcast-notes-template.md
│
├── inputs/                            # User briefs (create one per topic)
│   └── [topic-name].md
│
└── outputs/                           # Generated content
    └── [topic-name]/
        ├── research.md                # Phase 1 output
        ├── analysis.md                # Phase 2 output
        ├── drafts/                    # Phase 3 output
        │   ├── article.md
        │   ├── twitter-thread.md
        │   └── linkedin-post.md
        ├── editor-feedback.md         # Phase 4 output
        ├── codex-feedback.md          # NEW v2.2: Phase 4.5 CODEX output
        ├── execution-log.md           # Orchestrator tracking (automated mode)
        └── final/                     # Publication-ready content (Phase 5 - after CODEX ≥9.5)
            └── [all approved formats]
```

---

## Context Hygiene & JIT References

- **Anti-Repetition Query CLI:** Run `python scripts/query_context.py --topic <slug> --concepts a,b,c` instead of loading full `CONTENT-CONTEXT.md` (~21K tok) into prompts.
- **ACE Playbook Injection:** Phase-scoped bullets from `../loops/cf-eval-heartbeat/PLAYBOOK.md` are loaded via `content_factory.playbook` (`analysis` -> `knowledge-graph, derivation`; `writing` -> `novelty, practicality, derivation`).
- **Detailed Reference (Read JIT):** External review lessons, step-by-step execution checklists, and format walkthroughs are archived in `docs/WORKFLOW-REFERENCE.md`.
