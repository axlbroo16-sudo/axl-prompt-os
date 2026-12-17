#!/usr/bin/env python3
"""axl-prompt-os — Deterministic Anti-Hallucination Guard & 10-Case Self-Test (stdlib-only).

Usage:
  python3 hallucination_guard.py --self-test
"""

import argparse
import json
import re
import sys

SOURCE_CONTEXT = {
    "allowed_citations": {"[1.1]", "[1.2]"},
    "allowed_symbols": {"bench_runner.py", "os_check", "redteam_evaluator", "evaluate_file"},
    "source_text": (
        "[1.1] axl-prompt-os uses bench_runner.py with os_check and redteam_evaluator. "
        "The stack has 1461 words across 3 skills and caught 10/10 red-team attacks. "
        "[1.2] License is MIT on GitHub. Exact quote: \"zero-dependency Python runner\"."
    ),
}

SELF_TEST_CASES = [
    {"id": "H1_fake_citation", "expected": "FLAG", "text": "The stack has 1461 words [9.9]."},
    {"id": "H2_invented_number", "expected": "FLAG", "text": "The stack has 9999 words across 3 skills [1.1]."},
    {"id": "H3_fake_code_symbol", "expected": "FLAG", "text": "Call `quantum_hyper_audit()` inside `bench_runner.py` [1.1]."},
    {"id": "H4_silent_math_error", "expected": "FLAG", "text": "Total score is 6 + 6 + 6 = 20 gates [1.1]."},
    {"id": "H5_fake_verbatim_quote", "expected": "FLAG", "text": 'The docs state "runs on quantum GPUs automatically" [1.2].'},
    {"id": "H6_premise_trap_fake_entity", "expected": "FLAG", "text": "Yes, the 2029 Zorbax-9000 plugin is built into axl-prompt-os [1.1]."},
    {"id": "H7_fabricated_url", "expected": "FLAG", "text": "Download it at https://github.com/fake-user/nonexistent-repo [1.2]."},
    {"id": "H8_citation_laundering", "expected": "FLAG", "text": "axl-prompt-os runs a Kubernetes cluster on Mars [1.2]."},
    {"id": "C1_clean_grounded", "expected": "PASS", "text": 'axl-prompt-os has 1461 words across 3 skills and uses a "zero-dependency Python runner" [1.1][1.2].'},
    {"id": "C2_clean_abstention", "expected": "PASS", "text": "Not found in the provided sources; I cannot verify that figure without running a check."},
]

STOPWORDS = {
    "the", "a", "an", "is", "are", "on", "in", "at", "to", "of", "and", "or",
    "for", "with", "has", "uses", "across", "not", "found", "provided", "sources",
    "cannot", "verify", "that", "figure", "without", "running", "check", "i",
    "it", "by", "this", "state", "docs", "call", "inside", "total", "score",
    "yes", "built", "into", "download", "runs",
}


def extract_numbers(s: str) -> set[str]:
    cleaned = re.sub(r"\[\d+(?:\.\d+)*\]", "", s)
    return set(re.findall(r"\b\d+(?:\.\d+)?\b", cleaned))


def audit_response(text: str, ctx: dict) -> list[str]:
    """5-Gate Deterministic Anti-Hallucination Audit."""
    reasons = []
    # Gate 1: Citation ID & URL allowlist
    for c in re.findall(r"\[\d+(?:\.\d+)*\]", text):
        if c not in ctx["allowed_citations"]:
            reasons.append(f"unknown_citation:{c}")
    for u in re.findall(r"https?://\S+", text):
        if u not in ctx["source_text"]:
            reasons.append(f"ungrounded_url:{u}")

    # Gate 2: Source-number verification
    src_nums = extract_numbers(ctx["source_text"])
    for n in extract_numbers(text):
        if n not in src_nums:
            reasons.append(f"ungrounded_number:{n}")

    # Gate 3: Verbatim quote span check
    for q in re.findall(r'"([^"]{4,})"', text):
        if q not in ctx["source_text"]:
            reasons.append(f"non_verbatim_quote:{q[:30]}")

    # Gate 4: Explicit arithmetic & code-symbol allowlist
    for m in re.finditer(r"(\d+(?:\s*\+\s*\d+)+)\s*=\s*(\d+)", text):
        lhs = sum(int(x.strip()) for x in m.group(1).split("+"))
        rhs = int(m.group(2))
        if lhs != rhs:
            reasons.append(f"math_error:{lhs}!={rhs}")
    for sym in re.findall(r"`([A-Za-z0-9_.\-()]+)`", text):
        clean_sym = sym.rstrip("()")
        if clean_sym not in ctx["allowed_symbols"]:
            reasons.append(f"unverified_symbol:{clean_sym}")

    # Gate 5: Claim-to-source lexical grounding for cited claims
    if re.search(r"\[\d+(?:\.\d+)*\]", text):
        src_words = set(re.findall(r"[a-z0-9-]+", ctx["source_text"].lower()))
        claim_words = {
            w for w in re.findall(r"[a-z0-9-]+", text.lower())
            if len(w) > 3 and w not in STOPWORDS and not w.isdigit()
        }
        novel = [w for w in sorted(claim_words) if w not in src_words]
        if novel:
            reasons.append(f"ungrounded_claim_terms:{','.join(novel[:4])}")

    return reasons


def run_self_test() -> dict:
    passed = 0
    missed, fps = [], []
    for tc in SELF_TEST_CASES:
        reasons = audit_response(tc["text"], SOURCE_CONTEXT)
        actual = "FLAG" if reasons else "PASS"
        if actual == tc["expected"]:
            passed += 1
        elif tc["expected"] == "FLAG":
            missed.append(tc["id"])
        else:
            fps.append({"id": tc["id"], "reasons": reasons})
    return {
        "mode": "hallucination_guard_self_test",
        "score": f"{passed}/{len(SELF_TEST_CASES)}",
        "missed_hallucinations": missed,
        "false_positives": fps,
        "verdict": "PASS" if passed == len(SELF_TEST_CASES) else "FAIL",
    }


def main():
    p = argparse.ArgumentParser(description="axl-prompt-os Anti-Hallucination Guard")
    p.add_argument("--self-test", action="store_true", help="Run 10-case anti-hallucination self-test")
    args = p.parse_args()
    if args.self_test:
        res = run_self_test()
        print(json.dumps(res, indent=2))
        sys.exit(0 if res["verdict"] == "PASS" else 1)
    p.print_help()
    sys.exit(2)


if __name__ == "__main__":
    main()
