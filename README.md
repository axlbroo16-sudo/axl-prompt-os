# axl-prompt-os

A zero-bloat, self-verifying **3-Law Prompt OS** that turns rough requests into failure-proof specs, scales execution effort automatically, and deterministically benchmarks, red-teams, guards against hallucinations, and prunes prompts across any AI tool (Gemini, Claude Code, Cursor, Codex, or ChatGPT).

## The 3-Law Architecture

All three skills run in strict priority order so rules never collide:

```text
Live file/render safety > prompt-translator pause gate > saitama-scaling-protocol execution > prompt-bench pruning
```

1. **`skills/prompt-translator/` (Law 1 — Front-End Compiler)**
   Compiles rough requests into `[SCOPE | MODE]`, `DON'T`, `PASS CHECK`, and optional `PRIORITY` / `BAD vs GOOD` specs via Failure-Mode Inversion (or a portable Zero-Context 3-Sentence Prompt for fresh sessions). Runs silently on simple requests; pauses with at most 3 options only on ambiguous or live-file edits.
2. **`skills/saitama-scaling-protocol/` (Law 2 — Tiered Execution Engine)**
   Throttles scaffolding automatically across 3 tiers—skipping overhead on Tier 1 simple questions, running a compact audit on Tier 2 focused builds, and executing the full 5-Step Bedrock Protocol on Tier 3 major projects.
3. **`skills/prompt-bench/` (Law 3 — Deterministic Benchmark, Red-Team & Anti-Hallucination Gate)**
   Ships with two zero-dependency Python runners (`scripts/bench_runner.py` and `scripts/hallucination_guard.py`) plus a SHA-256 locked held-out binary eval suite (`references/held_out_evals.json`).

## Quick Start (Python 3.10+, zero dependencies)

```bash
# Run the 4-stage Prompt OS gauntlet (Stack + Trigger Overlap + 10/10 Red-Team + SHA-256 Lock)
python3 skills/prompt-bench/scripts/bench_runner.py --os-check skills

# Run the 10-case deterministic anti-hallucination guard self-test
python3 skills/prompt-bench/scripts/hallucination_guard.py --self-test

# Autonomous lossless pruning (dry-run; add --apply to save)
python3 skills/prompt-bench/scripts/bench_runner.py --evolve skills/prompt-translator/SKILL.md --gens 5
```

## Install in Your AI Tool

- **Gemini / Claude Code / Codex:** Import the three folders inside `skills/` as custom skills.
- **Cursor / Windsurf / ChatGPT:** Copy the three `SKILL.md` files into your project rules or custom instructions.

## GitHub Actions CI

`.github/workflows/prompt-os-ci.yml` automatically runs both `--os-check skills` and `hallucination_guard.py --self-test` on every push and pull request.

## Built by & Contact

Built by **Axl**.
For collaborations, internships, custom AI workflows, or feedback: **[axljohndiapera09@gmail.com](mailto:axljohndiapera09@gmail.com)**

## License

MIT — see [LICENSE](LICENSE).
