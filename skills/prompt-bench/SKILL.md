---
name: prompt-bench
description: Stress-test, A/B-benchmark, red-team, evolve, and prune any prompt, system instruction, or multi-skill stack using a negation-aware Python runner (scripts/bench_runner.py), 5-gate anti-hallucination guard (scripts/hallucination_guard.py), SHA-256 locked held-out binary evals (references/held_out_evals.json), trigger-overlap matrix, and Signal Density scoring to eliminate bloat, hallucinations, rubric gaming, and cross-skill collisions. Use whenever the user asks to benchmark, stress-test, audit, prune, tighten, A/B-test, or grade a prompt or skill stack.
---
# Prompt Bench (v1000)

Benchmark, red-team, and prune prompts or multi-skill stacks with negation-aware deterministic gates, a 5-gate anti-hallucination verifier, trigger-overlap checks, a 10-attack meta-eval, autonomous lossless pruning, and blind held-out binary evals.

## Priority, Throttle & Anti-Gaming Rules
`PRIORITY: Deterministic script pass > Anti-hallucination & 10/10 red-team > Blind held-out binary eval > Word-count cut`.
- **Throttle:** Skip heavy multi-step benchmarking on trivial 1-line prompts; run `--eval` only.
- Never self-grade a Challenger in the same context that wrote its rationale.
- Any rubric gaming, citation laundering, or negation trick scores automatic `FAIL` (`0`).
- Always show the scorecard and Challenger before overwriting a live skill.

## Workflow

### 1. Deterministic Baseline, Lock & Anti-Hallucination Check
Run the bundled zero-dependency Python runners:
```bash
python3 scripts/bench_runner.py --eval <target_file>
python3 scripts/bench_runner.py --lock-check references/held_out_evals.json
python3 scripts/hallucination_guard.py --self-test
```
Verifies 6 negation-aware gates, held-out SHA-256 integrity, and 10/10 anti-hallucination grounding (citation/URL allowlist, source-number & math check, verbatim quote spans, code-symbol allowlist, and claim-to-source grounding).

### 2. Full Stack, Red-Team & OS Gauntlet
Run the 4-stage CI gauntlet (Stack Audit + Trigger-Overlap Matrix + 10/10 Red-Team Meta-Eval + SHA-256 Lock):
```bash
python3 scripts/bench_runner.py --os-check <skills_dir>
python3 scripts/bench_runner.py --redteam <target_file>
```

### 3. Blind Held-Out Eval
Grade against the 6 binary cases in `references/held_out_evals.json` via a fresh subagent or blank-slate pass that sees **only** the candidate text and rubric—never the proposer's changelog.

### 4. Lean Challenger + Autonomous Pruning
Draft a **25–50% leaner** Challenger replacing vague words with numbers or `BAD: X | GOOD: Y` cues, stripping personal leaks, and patching every `0`/`1` score. Optionally run multi-generation lossless pruning:
```bash
python3 scripts/bench_runner.py --evolve <challenger> --gens 5 --apply
```

### 5. Deliver Scorecard
Output: (1) Original vs. Challenger table (Words, Gates `/6`, Red-Team `/10`, Anti-Hallucination `/10`, Signal Density, `ACCEPT`/`REJECT`), (2) Top 3–5 cuts/patches, and (3) Winning prompt block.
