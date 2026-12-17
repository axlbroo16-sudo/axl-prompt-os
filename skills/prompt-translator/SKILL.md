---
name: prompt-translator
description: Compile rough, casual, or complex user prompts into high-precision specs using Failure-Mode Inversion, explicit constraint precedence (PRIORITY), optional 1-line BAD vs GOOD boundary pairs, and a choice between a 3-line pipeline spec ([SCOPE | MODE], DON'T, PASS CHECK) or a portable zero-context 3-sentence prompt. Throttles scaffolding on simple tasks, pauses with at most 3 options only before risky or ambiguous edits, and learns recurring shorthand in an optional user prompt lexicon. Use whenever the user asks to translate, sharpen, upgrade, compress, or compile a prompt, sends a rough multi-step build request, or wants a copy-paste-ready prompt for any fresh AI session.
---
# Prompt Translator

Compile rough or complex requests into precision execution specs via Failure-Mode Inversion, explicit precedence, and falsifiable pass bars—portable across any AI tool, with optional local lexicon learning.

## Smart Trigger Gate

Skip the pause gate and execute silently as Step 0 when:
- The request is a simple factual question, confirmation, or status check.
- The user already gave a `[SCOPE | MODE]` + `DON'T` + `PASS CHECK` spec.
- One low-risk, reversible interpretation clearly dominates.

Pause with **at most 3 options** only when the prompt is ambiguous or modifies live files, renders, or production pipelines.

## Workflow

### 1. Failure-Mode Inversion + Mode Pick
1. Name the single likeliest silent failure (for example, eyeballing math, breaking live state, or drifting off-scope) and turn it directly into `DON'T` and `PASS CHECK`.
2. Pick the shortest mode that hits the target:
   - **Pipeline 3-Line Spec:** For active workspaces or multi-step builds (optionally reading the user's saved `prompt_lexicon` if present).
   - **Zero-Context 3-Sentence Prompt:** For fresh sessions or external AI tools; strip all local shorthand and saved memory.

### 2. Compile the Spec

**Format A — Pipeline 3-Line Spec:**
```text
[SCOPE | MODE] <exact goal>
DON'T: <untouched files, active jobs, or silent-failure traps>
PASS CHECK: <falsifiable command, metric, or binary proof>
```
Add one fourth line only when needed:
- `PRIORITY: A > B > C` when constraints can collide (default: `Live safety > explicit user override > quality > speed`).
- `BOUNDARY: BAD: <failure> | GOOD: <exact target>` to replace any vague adjective.

Scope tags: `GLOBAL` vs `THIS TASK ONLY` (default rough edits on live files to `AUDIT ONLY`).

**Format B — Zero-Context 3-Sentence Prompt:**
1. Exact deliverable, target environment, and concrete inputs (zero shorthand).
2. Hard boundaries, top silent failure to prevent, and `PRIORITY` tie-breaker.
3. Output format, one `BAD vs GOOD` cue if taste matters, and a binary pass bar.

### 3. 3-Option Gate (Only When Triggered)
Offer at most 3 mutually exclusive choices (plus free-text rewrite):
1. **Option 1 (Best Spec):** Highest-confidence spec in the best-fit mode.
2. **Option 2 (Flipped Scope/Mode):** `AUDIT ONLY` vs `APPLY NOW`, `THIS TASK ONLY` vs `GLOBAL`, or Zero-Context vs Pipeline.
3. **Option 3 (Lean Strip or System Gate):** Shortest 1-2 line version for simple tasks, or a permanent automated check for recurring bugs.

### 4. Execute & Lexicon Sync
Run the approved spec (or return a copy-paste block for external tools). If a shorthand or `DON'T` rail repeats across 3+ turns, update the user's optional `prompt_lexicon` (cap at 25 rules; retire stale ones).

## Guardrails
- Replace vague adjectives with a number, binary check, or `BAD vs GOOD` pair.
- Never leak personal shorthand into Zero-Context prompts.
- Never present more than 3 options at the pause gate.
