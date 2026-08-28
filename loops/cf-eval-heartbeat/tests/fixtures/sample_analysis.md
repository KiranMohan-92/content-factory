# Analysis: Sample Topic

## Problem Restatement

Knowledge workers re-prompt line-by-line and never compound leverage. The brief's thesis:
the fix is a shift from operating a tool to managing an agent via scope plus checkpoints.

## Systematic Evaluation

### Explanation 1: Tool→Agent Delegation Mental-Model Shift (brief thesis)

1. **Hard-to-Vary**: PASS
   - Substitution attempts: Swap "scope + checkpoint + spot-verify" for "better/more prompts" → breaks (that's a different mechanism). Swap the delegation analogy for "operate the tool more skillfully" → breaks (reintroduces the fixed-operation frame). Swap "checkpoint at decision points" for "trust the agent's output" → breaks the thesis.
   - Reasoning: Components are load-bearing.

2. **Mechanism**: PASS
   - Causal chain: agent has an internal decision surface → it resolves ambiguity itself → errors originate in the agent's judgment → verification must move to outputs at judgment points.
   - Reasoning: Structural/causal account.

3. **Reach**: PASS
   - Also explains why prior managers adapt faster, and why context-engineering alone is not enough.

4. **Rejectability**: PASS
   - Falsification: managers show no better agentic leverage than non-managers at equal usage.

5. **Integration**: PASS
   - Connects to principal-agent literature and step-by-step verification research.

**Score: 5/5 — Good explanation, conditional on mechanics-not-trust scoping.**

### Explanation 2: Reliability/Tooling Problem

1. **Hard-to-Vary**: FAIL
   - Substitution: swap "not reliable enough" for "still too early" → still explains equally well. Any reliability level can be met with "still not enough."
   - Reasoning: Easy-to-vary retreat.

2. **Mechanism**: PASS
   - Causal chain: agent confidence is decorrelated from accuracy → silent failure → checkpoints miss what is not signaled.

3. **Reach**: FAIL
   - Does not explain individual variance at the same reliability level.

4. **Rejectability**: PASS
   - Falsification: reliability metrics rise while leverage still fails among well-managed users.

5. **Integration**: PASS
   - Connects to evaluation research.

**Score: 3/5 — A real constraint, not a rival explanation of compounding.**
