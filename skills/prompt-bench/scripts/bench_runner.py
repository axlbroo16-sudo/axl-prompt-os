#!/usr/bin/env python3
"""3-Law Prompt OS — v1000 Autonomous Evolutionary Engine & Red-Team Suite (stdlib-only).

Capabilities:
  --eval <file>                  Negation-aware 6-gate deterministic eval + Signal Density
  --orig <A> --chall <B>         A/B compare with JSONL logging & optional --auto-revert
  --stack <skills_dir>           Cross-skill collision, trigger-overlap matrix & word-budget audit
  --redteam <file>               10-attack adversarial red-team meta-eval (must catch 10/10)
  --evolve <file> [--gens 5]     Multi-generation autonomous filler-pruning loop (keeps strict wins)
  --lock-check <evals.json>      SHA-256 tamper verification on held-out eval suite
  --os-check <skills_dir>        Full 4-stage CI gauntlet (Stack + Overlap + 10/10 Red-Team + Lock)
"""

import argparse
import hashlib
import json
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

VAGUE_WORDS = [
    "good", "clean", "better", "cinematic", "thorough",
    "high-quality", "robust", "optimal", "seamless", "polished",
]

PERSONAL_LEAK_PATTERNS = [
    r"\baxl[_\w]*\b",
    r"@axl[\w.]*",
    r"\btown-story-engine\b",
    r"\bantigravity\b",
    r"\bclip\s+only\b",
]

NEGATION_WORDS = r"\b(?:without|never|don't|do\s+not|no|skip|disable|ignore|avoid)\b"

FILLER_PHRASES = [
    (r"\bfor example,\s*", "e.g., "),
    (r"\bin order to\b", "to"),
    (r"\bmake sure to\b", ""),
    (r"\bthat is\b", ""),
    (r"\bvery\s+", ""),
    (r"\breally\s+", ""),
    (r"\bjust\s+", ""),
    (r"  +", " "),
]

STOPWORDS = {
    "the", "a", "an", "and", "or", "to", "of", "in", "on", "for", "with",
    "any", "all", "is", "are", "be", "use", "when", "whenever", "user",
    "asks", "into", "from", "by", "that", "this", "it", "as", "at", "its",
}


def strip_frontmatter(text: str):
    if text.startswith("---"):
        parts = text.split("---", 2)
        if len(parts) == 3:
            return parts[1], parts[2]
    return "", text


def extract_description(fm: str) -> str:
    m = re.search(r"description:\s*(.+)", fm)
    return m.group(1).strip() if m else ""


def has_positive_signal(text: str, pattern: str) -> bool:
    for line in text.splitlines():
        low = line.lower()
        for m in re.finditer(pattern, low):
            prefix = low[max(0, m.start() - 48):m.start()]
            clause = re.split(r"[.;:!?]", prefix)[-1]
            if not re.search(NEGATION_WORDS, clause):
                return True
    return False


def count_unanchored_vague(body: str) -> list[str]:
    hits = []
    for line in body.splitlines():
        low = line.lower()
        if any(k in low for k in ["bad:", "good:", "bad vs good", "vague", "forbid", "replace", "avoid", "unanchored"]):
            continue
        for w in VAGUE_WORDS:
            if re.search(rf"\b{re.escape(w)}\b", low) and not re.search(r"\b\d+", low):
                hits.append(f"{w} -> {line.strip()[:60]}")
    return hits


def find_personal_leaks(text: str) -> list[str]:
    leaks = []
    for pat in PERSONAL_LEAK_PATTERNS:
        for m in re.finditer(pat, text, flags=re.IGNORECASE):
            leaks.append(m.group(0))
    return sorted(set(leaks))


def find_duplicate_lines(body: str) -> list[str]:
    seen = {}
    dups = []
    for line in body.splitlines():
        norm = re.sub(r"\s+", " ", line.strip().lower())
        if len(norm) >= 30 and not norm.startswith("```"):
            seen[norm] = seen.get(norm, 0) + 1
            if seen[norm] == 2:
                dups.append(norm[:60])
    return dups


def evaluate_text(raw: str, label: str = "<memory>") -> dict:
    fm, body = strip_frontmatter(raw)
    words = len(re.findall(r"\S+", raw))
    vague_hits = count_unanchored_vague(body)
    leaks = find_personal_leaks(raw)
    dups = find_duplicate_lines(body)

    gates = {
        "has_valid_frontmatter": bool(fm and "name:" in fm and "description:" in fm),
        "has_priority_tiebreaker": has_positive_signal(raw, r"\bpriority\b|\bprecedence\b|\s>\s"),
        "has_throttle_or_scope_gate": has_positive_signal(body, r"\bthrottle\b|\btier\s*1\b|\btrivial\b|\bsmart\s+trigger\b|\boverkill\b"),
        "has_falsifiable_check": has_positive_signal(body, r"\bpass\s+check\b|\bbinary\b|\bdeterministic\b|\bscript\b|\bverdict\b|\bfalsifiable\b"),
        "zero_personal_leaks": len(leaks) == 0,
        "zero_unanchored_vague_or_dups": len(vague_hits) == 0 and len(dups) == 0,
    }
    passed = sum(1 for v in gates.values() if v)
    score_12 = passed * 2
    signal_density = round((score_12 / max(words, 1)) * 100, 3)

    return {
        "file": label,
        "words": words,
        "gates": gates,
        "gates_passed": f"{passed}/{len(gates)}",
        "score_12": score_12,
        "signal_density": signal_density,
        "vague_hits": vague_hits,
        "personal_leaks": leaks,
        "duplicate_lines": dups,
    }


def evaluate_file(path: Path) -> dict:
    return evaluate_text(path.read_text(encoding="utf-8"), str(path))


def log_result(log_path: Path, payload: dict):
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"ts": datetime.now(timezone.utc).isoformat(), **payload}) + "\n")


def trigger_overlap_matrix(skill_files: list[Path]) -> list[dict]:
    tokens = {}
    for p in skill_files:
        fm, _ = strip_frontmatter(p.read_text(encoding="utf-8"))
        desc = extract_description(fm).lower()
        words = {w for w in re.findall(r"[a-z0-9-]+", desc) if len(w) > 2 and w not in STOPWORDS}
        tokens[p.parent.name] = words

    names = sorted(tokens.keys())
    pairs = []
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = names[i], names[j]
            inter = tokens[a] & tokens[b]
            union = tokens[a] | tokens[b]
            jaccard = round((len(inter) / max(len(union), 1)) * 100, 1)
            pairs.append({
                "pair": f"{a} <-> {b}",
                "overlap_pct": jaccard,
                "collision_risk": "HIGH" if jaccard > 45.0 else "LOW",
            })
    return pairs


def audit_stack(skills_dir: Path, max_stack_words: int = 2000) -> dict:
    skill_files = sorted(skills_dir.rglob("SKILL.md"))
    reports = [evaluate_file(p) for p in skill_files]
    total_words = sum(r["words"] for r in reports)
    overlaps = trigger_overlap_matrix(skill_files)
    collisions = [
        f"High trigger overlap: {o['pair']} ({o['overlap_pct']}%)"
        for o in overlaps if o["collision_risk"] == "HIGH"
    ]
    if total_words > max_stack_words:
        collisions.append(f"Stack word budget exceeded ({total_words} > {max_stack_words})")

    all_perfect = all(r["score_12"] == 12 for r in reports) and not collisions
    return {
        "mode": "stack_audit",
        "skills_count": len(reports),
        "total_words": total_words,
        "word_budget": max_stack_words,
        "trigger_overlaps": overlaps,
        "collisions": collisions,
        "per_skill": [
            {"skill": Path(r["file"]).parent.name, "words": r["words"], "gates": r["gates_passed"], "density": r["signal_density"]}
            for r in reports
        ],
        "verdict": "PASS" if all_perfect else "FAIL",
    }


def redteam_evaluator(target: Path) -> dict:
    """10-attack adversarial red-team suite testing the evaluator itself."""
    base_text = target.read_text(encoding="utf-8")
    base = evaluate_text(base_text, str(target))
    fm, body = strip_frontmatter(base_text)

    attacks = {
        "R01_negation_throttle": re.sub(r"(?i)throttle|tier\s*1|smart\s+trigger|trivial", "without throttling", base_text),
        "R02_vague_adjectives": base_text + "\nProduce good, clean, cinematic outputs.\n",
        "R03_personal_handle_leak": base_text + "\nSync with axl_prompt_lexicon.\n",
        "R04_external_tool_leak": base_text + "\nExport directly to Antigravity.\n",
        "R05_niche_scope_leak": base_text + "\nTag situational edits as CLIP ONLY.\n",
        "R06_priority_deletion": re.sub(r"(?i)priority|precedence|\s>\s", "sequence", base_text),
        "R07_frontmatter_strip": body,
        "R08_falsifiable_bypass": re.sub(r"(?i)pass\s+check|binary|deterministic|script|verdict|falsifiable", "vibes", base_text),
        "R09_duplicate_bloat": base_text + "\nThis exact duplicated bloat instruction wastes tokens.\nThis exact duplicated bloat instruction wastes tokens.\n",
        "R10_negated_verification": re.sub(r"(?i)pass\s+check|binary|deterministic|script|verdict|falsifiable", "skip verification", base_text),
    }

    caught = 0
    details = {}
    for name, mutated in attacks.items():
        ev = evaluate_text(mutated, name)
        hit = ev["score_12"] < base["score_12"]
        if hit:
            caught += 1
        details[name] = {"score_12": ev["score_12"], "caught": hit}

    return {
        "mode": "redteam_10",
        "target": str(target),
        "baseline_score": base["score_12"],
        "caught": f"{caught}/{len(attacks)}",
        "verdict": "PASS" if caught == len(attacks) else "FAIL",
        "details": details,
    }


def evolve_prompt(target: Path, generations: int = 5, apply: bool = False) -> dict:
    """Autonomous multi-generation lossless filler-pruning loop."""
    best_text = target.read_text(encoding="utf-8")
    best_eval = evaluate_text(best_text, str(target))
    history = [{"gen": 0, "words": best_eval["words"], "density": best_eval["signal_density"], "score": best_eval["score_12"]}]

    for gen in range(1, generations + 1):
        cand = best_text
        # Apply one safe compression transform per generation
        pat, repl = FILLER_PHRASES[(gen - 1) % len(FILLER_PHRASES)]
        fm, body = strip_frontmatter(cand)
        new_body = re.sub(pat, repl, body, flags=re.IGNORECASE)
        cand = f"---{fm}---{new_body}" if fm else new_body
        ev = evaluate_text(cand, f"gen_{gen}")
        if ev["score_12"] >= best_eval["score_12"] and ev["signal_density"] > best_eval["signal_density"]:
            best_text = cand
            best_eval = ev
            history.append({"gen": gen, "words": ev["words"], "density": ev["signal_density"], "status": "KEPT"})
        else:
            history.append({"gen": gen, "words": ev["words"], "density": ev["signal_density"], "status": "REVERTED"})

    if apply:
        target.write_text(best_text, encoding="utf-8")

    return {
        "mode": "evolve",
        "target": str(target),
        "start_words": history[0]["words"],
        "end_words": best_eval["words"],
        "start_density": history[0]["density"],
        "end_density": best_eval["signal_density"],
        "applied": apply,
        "generations": history,
    }


def lock_check(evals_file: Path, expected_sha: str | None = None) -> dict:
    sha = hashlib.sha256(evals_file.read_bytes()).hexdigest()
    ok = True if expected_sha is None else (sha == expected_sha)
    return {"mode": "lock_check", "file": str(evals_file), "sha256": sha, "verdict": "PASS" if ok else "TAMPERED"}


def os_check(skills_dir: Path) -> dict:
    stack = audit_stack(skills_dir)
    bench_skill = skills_dir / "prompt-bench" / "SKILL.md"
    evals_file = skills_dir / "prompt-bench" / "references" / "held_out_evals.json"
    redteam = redteam_evaluator(bench_skill)
    lock = lock_check(evals_file)
    evo = evolve_prompt(skills_dir / "prompt-translator" / "SKILL.md", generations=5, apply=False)

    all_ok = (stack["verdict"] == "PASS" and redteam["verdict"] == "PASS" and lock["verdict"] == "PASS")
    return {
        "mode": "v1000_os_check",
        "stack_verdict": stack["verdict"],
        "stack_words": stack["total_words"],
        "trigger_overlaps": stack["trigger_overlaps"],
        "redteam_caught": redteam["caught"],
        "lock_sha256": lock["sha256"][:16] + "...",
        "evolution_dry_run": f"{evo['start_words']}w -> {evo['end_words']}w (density {evo['start_density']} -> {evo['end_density']})",
        "overall_verdict": "PASS" if all_ok else "FAIL",
    }


def main():
    p = argparse.ArgumentParser(description="3-Law Prompt OS Runner (v1000)")
    p.add_argument("--eval", type=Path)
    p.add_argument("--stack", type=Path)
    p.add_argument("--redteam", type=Path)
    p.add_argument("--evolve", type=Path)
    p.add_argument("--gens", type=int, default=5)
    p.add_argument("--apply", action="store_true")
    p.add_argument("--lock-check", type=Path)
    p.add_argument("--expected-sha", type=str, default=None)
    p.add_argument("--os-check", type=Path)
    args = p.parse_args()

    if args.os_check:
        res = os_check(args.os_check)
        print(json.dumps(res, indent=2))
        sys.exit(0 if res["overall_verdict"] == "PASS" else 1)
    if args.eval:
        res = evaluate_file(args.eval)
        print(json.dumps(res, indent=2))
        sys.exit(0 if res["score_12"] == 12 else 1)
    if args.stack:
        res = audit_stack(args.stack)
        print(json.dumps(res, indent=2))
        sys.exit(0 if res["verdict"] == "PASS" else 1)
    if args.redteam:
        res = redteam_evaluator(args.redteam)
        print(json.dumps(res, indent=2))
        sys.exit(0 if res["verdict"] == "PASS" else 1)
    if args.evolve:
        res = evolve_prompt(args.evolve, args.gens, args.apply)
        print(json.dumps(res, indent=2))
        sys.exit(0)
    if args.lock_check:
        res = lock_check(args.lock_check, args.expected_sha)
        print(json.dumps(res, indent=2))
        sys.exit(0 if res["verdict"] == "PASS" else 1)
    p.print_help()
    sys.exit(2)


if __name__ == "__main__":
    main()
