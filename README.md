# axl-prompt-os

A zero-bloat, self-verifying **4-Law Prompt OS** that turns rough requests into failure-proof specs, scales execution effort automatically, deterministically benchmarks and guards against hallucinations, and compounds context over long chats so AI gets sharper instead of degrading.

## The 4-Law Architecture

```text
Live file/render safety > Law 1 compiler pause > Law 2 Tiered Bedrock > Law 3 benchmark & anti-hallucination > Law 4 context compounding
```

1. **`skills/prompt-translator/` (Law 1 — Front-End Compiler)**
   Compiles rough requests into `[SCOPE | MODE]`, `DON'T`, `PASS CHECK`, and optional `PRIORITY` / `BAD vs GOOD` specs via Failure-Mode Inversion (or a portable Zero-Context 3-Sentence Prompt). Runs silently on simple requests; pauses with at most 3 options only on ambiguous or live-file edits.
2. **`skills/saitama-scaling-protocol/` (Law 2 — Tiered Execution Engine)**
   Throttles scaffolding automatically across 3 tiers—skipping overhead on Tier 1 simple questions, running a compact audit on Tier 2 focused builds, and executing the full 5-Step Bedrock Protocol on Tier 3 major projects.
3. **`skills/prompt-bench/` (Law 3 & Law 4 — Deterministic Runners & Context Compounding)**
   Ships with three zero-dependency Python runners plus a SHA-256 locked held-out binary eval suite (`references/held_out_evals.json`):
   - `scripts/bench_runner.py` — 6-gate negation-aware eval, trigger-overlap collision matrix, 10/10 red-team meta-eval, and lossless evolutionary pruning.
   - `scripts/hallucination_guard.py` — 5-gate deterministic anti-hallucination verifier (`10/10` self-test, `0` false positives).
   - `scripts/context_compactor.py` — Law 4 Delta-State Ledger that purges superseded decisions, deduplicates failure rules, and enforces a hard `≤250`-word ceiling even under 50-turn overflow stress.

## Quick Start (Python 3.10+, zero dependencies)

```bash
# 1. Run the 4-stage Prompt OS gauntlet
python3 skills/prompt-bench/scripts/bench_runner.py --os-check skills

# 2. Run the 10-case anti-hallucination guard self-test
python3 skills/prompt-bench/scripts/hallucination_guard.py --self-test

# 3. Run the Law 4 context-compounding self-test (20-turn contradictions + 50-turn overflow)
python3 skills/prompt-bench/scripts/context_compactor.py --self-test
```

## Install in Your AI Tool

- **Gemini / Claude Code / Codex:** Import the three folders inside `skills/` as custom skills.
- **Cursor / Windsurf / ChatGPT:** Copy the three `SKILL.md` files into your project rules or custom instructions.

## GitHub Actions CI

`.github/workflows/prompt-os-ci.yml` automatically runs all three deterministic suites (`--os-check`, `hallucination_guard.py`, and `context_compactor.py`) on every push and pull request.

## Built by & Contact

Built by **Axl**.
For collaborations, internships, custom AI workflows, or feedback: **[axljohndiapera09@gmail.com](mailto:axljohndiapera09@gmail.com)**

## License

MIT — see [LICENSE](LICENSE).
