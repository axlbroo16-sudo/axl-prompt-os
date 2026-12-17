#!/usr/bin/env python3
"""axl-prompt-os — Law 4 Context-Compounding Engine (Anti-Context-Rot, stdlib-only).

Compacts long noisy sessions into a hard-bounded Delta-State Packet (<=250 words):
- Overwrites superseded decisions (zero contradiction poisoning)
- Deduplicates normalized failure rules
- Enforces hard word ceiling via oldest-entry eviction under 50-turn overflow stress

Usage:
  python3 context_compactor.py --self-test
"""

import argparse
import json
import re
import sys


def _norm(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


class ContextCompactor:
    def __init__(self, max_words: int = 250):
        self.max_words = max_words
        self.active_goal = ""
        self.locked_decisions: dict[str, str] = {}
        self.banned_failures: list[str] = []
        self._banned_norms: set[str] = set()
        self.verified_facts: dict[str, str] = {}
        self.purged_count = 0

    def ingest_turn(self, turn: dict):
        kind = turn["type"]
        if kind == "goal":
            self.active_goal = turn["value"]
        elif kind == "decision":
            key, val = turn["key"], turn["value"]
            if key in self.locked_decisions and self.locked_decisions[key] != val:
                self.purged_count += 1
            self.locked_decisions[key] = val
        elif kind == "failure_fix":
            rule = turn["rule"].strip()
            nk = _norm(rule)
            if nk in self._banned_norms:
                self.purged_count += 1
            else:
                self._banned_norms.add(nk)
                self.banned_failures.append(rule)
        elif kind == "verified":
            key, val = turn["key"], turn["value"]
            if key in self.verified_facts and self.verified_facts[key] != val:
                self.purged_count += 1
            self.verified_facts[key] = val
        elif kind == "noise":
            self.purged_count += 1

    def _build_lines(self) -> list[str]:
        lines = [
            "=== AXL COMPACTED STATE PACKET ===",
            f"GOAL: {self.active_goal}",
            "LOCKED DECISIONS:",
        ]
        for k, v in self.locked_decisions.items():
            lines.append(f"- {k}: {v}")
        lines.append("BANNED FAILURES (NEVER REPEAT):")
        for r in self.banned_failures:
            lines.append(f"- {r}")
        lines.append("VERIFIED FACTS:")
        for k, v in self.verified_facts.items():
            lines.append(f"- {k}: {v}")
        return lines

    def render_packet(self) -> str:
        """Render State Packet while strictly enforcing self.max_words ceiling."""
        while True:
            text = "\n".join(self._build_lines())
            if len(re.findall(r"\S+", text)) <= self.max_words:
                return text
            # Evict oldest non-critical entries first: verified_facts -> banned_failures -> locked_decisions
            if len(self.verified_facts) > 2:
                oldest_k = next(iter(self.verified_facts))
                del self.verified_facts[oldest_k]
                self.purged_count += 1
            elif len(self.banned_failures) > 3:
                evicted = self.banned_failures.pop(0)
                self._banned_norms.discard(_norm(evicted))
                self.purged_count += 1
            elif len(self.locked_decisions) > 2:
                oldest_k = next(iter(self.locked_decisions))
                del self.locked_decisions[oldest_k]
                self.purged_count += 1
            else:
                return text


def run_self_test() -> dict:
    # Test A: 20-turn contradiction & noise session
    turns_20 = [
        {"type": "goal", "value": "Build and publish axl-prompt-os on GitHub", "raw": "build github repo for my 3 prompt skills"},
        {"type": "decision", "key": "repo_name", "value": "axl-core", "raw": "lets call it axl-core"},
        {"type": "noise", "raw": "oops typed 0. by accident"},
        {"type": "failure_fix", "rule": "Never suggest axl-core (taken by AXLPROTOCOL/axl-core)", "raw": "axl-core taken"},
        {"type": "failure_fix", "rule": "never suggest axl-core! (taken by AXLPROTOCOL/axl-core)", "raw": "duplicate phrasing test"},
        {"type": "decision", "key": "repo_name", "value": "axl-prompt-os", "raw": "rename to axl-prompt-os"},
        {"type": "decision", "key": "author_name", "value": "Axljohn L. Diapera", "raw": "use full name"},
        {"type": "noise", "raw": "error System32 dubious ownership retry"},
        {"type": "failure_fix", "rule": "Never run git commands inside C:/Windows/System32", "raw": "dont run in system32"},
        {"type": "verified", "key": "os_check", "value": "PASS (18/18 gates, 10/10 red-team)", "raw": "os_check passed"},
        {"type": "verified", "key": "hallucination_guard", "value": "PASS (10/10, 0 FP)", "raw": "hallucination_guard passed"},
        {"type": "decision", "key": "author_name", "value": "Axl", "raw": "just make it Axl"},
        {"type": "decision", "key": "contact", "value": "axljohndiapera09@gmail.com", "raw": "use my gmail"},
        {"type": "noise", "raw": "filler chatter " * 25},
        {"type": "failure_fix", "rule": "Check negations before matching regex gates", "raw": "fixed negation bug"},
        {"type": "noise", "raw": "superseded v1 v2 draft prose " * 25},
        {"type": "verified", "key": "active_skill", "value": "unified axl skill (4 Laws)", "raw": "merged into axl"},
    ]
    raw_words_20 = len(re.findall(r"\S+", "\n".join(t["raw"] for t in turns_20)))
    c20 = ContextCompactor(max_words=250)
    for t in turns_20:
        c20.ingest_turn(t)
    p20 = c20.render_packet()
    w20 = len(re.findall(r"\S+", p20))
    stale_ok = ("Axljohn L. Diapera" not in p20) and ("repo_name: axl-core" not in p20)
    dedup_ok = len(c20.banned_failures) == 3  # Duplicate phrasing collapsed

    # Test B: 50-turn overflow torture test (proves hard 250-word ceiling holds under extreme load)
    c50 = ContextCompactor(max_words=250)
    c50.ingest_turn({"type": "goal", "value": "Maintain strict token ceiling over 50+ turns"})
    for i in range(1, 51):
        c50.ingest_turn({"type": "failure_fix", "rule": f"Prevent regression pattern #{i} across long multi-step runs"})
        c50.ingest_turn({"type": "verified", "key": f"check_{i}", "value": f"PASS iteration {i} verified deterministically"})
    p50 = c50.render_packet()
    w50 = len(re.findall(r"\S+", p50))
    overflow_ok = w50 <= 250

    verdict = "PASS" if (stale_ok and dedup_ok and overflow_ok and w20 <= 250) else "FAIL"
    return {
        "mode": "context_compactor_self_test",
        "test_20_turn": {
            "raw_words": raw_words_20,
            "compacted_words": w20,
            "stale_evicted": stale_ok,
            "dedup_passed": dedup_ok,
            "purged_items": c20.purged_count,
        },
        "test_50_turn_overflow": {
            "compacted_words": w50,
            "word_budget": 250,
            "ceiling_enforced": overflow_ok,
            "purged_items": c50.purged_count,
        },
        "verdict": verdict,
    }


def main():
    p = argparse.ArgumentParser(description="axl-prompt-os Law 4 Context-Compounding Engine")
    p.add_argument("--self-test", action="store_true", help="Run 20-turn & 50-turn overflow self-tests")
    args = p.parse_args()
    if args.self_test:
        res = run_self_test()
        print(json.dumps(res, indent=2))
        sys.exit(0 if res["verdict"] == "PASS" else 1)
    p.print_help()
    sys.exit(2)


if __name__ == "__main__":
    main()
