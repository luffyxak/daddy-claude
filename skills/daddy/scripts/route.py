#!/usr/bin/env python3
"""Suggest which daddy-claude skills fit a request, and in what order.

Usage:
    route.py "add a password reset flow"
    route.py --json "why is checkout slow"

Scoring combines a table of common intents (each mapped to a chain of skills) with word
overlap against every installed skill's description, so skills added later are found too.
Standard library only.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path

SKILLS_DIR = Path(__file__).resolve().parents[2]

STOPWORDS = {
    "a", "an", "and", "any", "are", "as", "at", "be", "by", "can", "do", "for", "from", "how", "i", "in",
    "into", "is", "it", "its", "me", "my", "of", "on", "or", "our", "so", "that", "the", "this", "to",
    "use", "using", "we", "when", "with", "you", "your", "want", "need", "please", "make", "get", "some", "all", "them", "they", "out",
}  # fmt: skip

# Intent table: (pattern, chain of skills, why). Order inside a chain is the order to run them.
INTENTS: list[tuple[str, list[str], str]] = [
    (
        r"^\s*help\b|\bwhich skill\b|\bwhat (does|do) (the )?(gear|skill|daddy|luffy|agent|hook)|\bwhat can (you|daddy)\b",
        ["help"],
        "a question about the toolkit",
    ),
    (r"\bgear\s*(2|2nd|second|two)\b", ["gear-2nd"], "asked for Gear 2nd"),
    (r"\bgear\s*(3|3rd|third|three)\b", ["gear-3rd"], "asked for Gear 3rd"),
    (r"\bgear\s*(4|4th|fourth|four)\b", ["gear-4th"], "asked for Gear 4th"),
    (r"\bgear\s*(5|5th|fifth|five)\b", ["gear-5th"], "asked for Gear 5th"),
    (
        r"\bgrill me\b|\binterview me\b|\bask me (questions|everything)\b|\b(rough|vague) idea\b",
        ["grill-me", "plan"],
        "requirements need asking first",
    ),
    (
        r"\bci\b.{0,30}\b(red|fail\w*|broken)\b|\b(build|checks?|pipeline|workflow)s? (is |are )?(red|failing|broken)\b"
        r"|\bfix (the )?ci\b",
        ["ci-fix", "verify"],
        "CI is failing",
    ),
    (
        r"\bblast radius\b|\bwhat (could|can|might|will) (this|it) break\b|\bsafe to (merge|ship|deploy)\b",
        ["blast-radius", "challenge"],
        "risk of a change",
    ),
    (r"\badversarial\b|\btry to break\b|\bchallenge (this|the|my)\b|\bred.?team\b", ["challenge"], "proof-only review"),
    (
        r"\barena\b|\bbest of \d|\btry (a few|several|multiple|two|three|\d+) (ways|approaches|designs|versions)"
        r"|\bcompare approaches\b",
        ["arena"],
        "several attempts to compare",
    ),
    (
        r"\bwhat did (i|we) (do|get done|ship|work on)\b|\brecap\b|\bstandup\b|\bwhere (did )?we (leave|left) off\b"
        r"|\bwhat did we decide\b",
        ["recall"],
        "recovering context",
    ),
    (
        r"\breflect\b|\bwhat did we learn\b|\bremember (this|that) for next time\b|\blessons? learned\b",
        ["reflect"],
        "saving lessons",
    ),
    (
        r"\bkeeps? (making|doing|breaking|forgetting|adding|using)\b|\bsame mistake\b|\brepeated mistakes?\b"
        r"|\bstop (doing|making) (this|that)\b",
        ["correct"],
        "a repeated mistake",
    ),
    (
        r"\bsharpen\b|\bimprove (this|my) prompt\b|\bbetter prompt\b|\bwhat am i missing\b",
        ["sharpen"],
        "a deeper request",
    ),
    (
        r"\bagent.?(ready|friendly)\b|\bready for (agents|claude|ai)\b|\bset (this|the) repo up for (claude|agents|ai)\b",
        ["agent-ready"],
        "agent readiness",
    ),
    (
        r"\bloop\b|\buntil (it'?s |they )?(done|green|clean|pass\w*)\b|\buntil (all )?(the )?tests pass\b",
        ["loop"],
        "repeat until a finish line",
    ),
    (r"\b(unslop|ai.?sounding|sounds like ai|humani[sz]e)\b", ["unslop"], "AI-sounding prose"),
    (
        r"\b(bug|broken|crash|error|exception|fails?|failing|regression|doesn'?t work|not working|stack ?trace)\b",
        ["luffy", "debug", "verify"],
        "something is broken",
    ),
    (
        r"\b(add|build|implement|create|new) (a |an |the )?(feature|endpoint|page|screen|command|flow|api|component)\b",
        ["luffy", "plan", "tdd", "verify", "review", "git-ship"],
        "a new feature",
    ),
    (
        r"\b(app|product|saas|mvp|prototype|website|platform) from scratch\b|\bbuild (me )?(an?|the) (app|product|saas|mvp|website)\b",
        ["gear-5th"],
        "a whole product",
    ),
    (
        r"\b(test plan|test strategy|testing strategy|what tests|coverage|e2e|end.to.end|integration tests?|load test)\b"
        r"|\b(plan|all|every|kinds? of|full) (\w+ ){0,2}(tests?|testing)\b",
        ["luffy", "test-plan"],
        "testing strategy",
    ),
    (r"\b(write|add) (unit )?tests?\b|\btest.?first\b|\btdd\b|red.green", ["luffy", "tdd"], "tests for behavior"),
    (
        r"\b(secur\w*|vulnerab\w*|pentest|threat model|owasp|cve|xss|sql injection|ssrf|auth bypass|secrets?)\b",
        ["luffy", "security"],
        "security",
    ),
    (
        r"\b(ready for production|production.ready|prod.ready|go live|release candidate|ship to production)\b",
        ["luffy", "test-plan", "security", "launch"],
        "production readiness",
    ),
    (
        r"\b(deploy\w*|production|launch|release|docker\w*|kubernetes|k8s|ci/cd|hosting)\b",
        ["luffy", "launch"],
        "getting to production",
    ),
    (
        r"\b(slow|faster|speed up|performance|perf|latency|memory leak|optimi[sz]e|profil\w*|benchmark)\b",
        ["luffy", "perf"],
        "performance",
    ),
    (r"\b(review|pr|pull request|diff|code review)\b", ["review"], "reviewing a change"),
    (
        r"\b(refactor\w*|clean ?up|simplif\w*|restructur\w*|tech debt|untangle)\b",
        ["luffy", "refactor", "verify"],
        "restructuring",
    ),
    (
        r"\b(deslop|slop|generated code)\b(?!.{0,20}\b(readme|docs?|prose|copy)\b)",
        ["deslop"],
        "removing slop from code",
    ),
    (
        r"\bslop\b.{0,20}\b(readme|docs?|prose|copy)\b|\b(readme|docs?|prose|copy)\b.{0,20}\bslop\b",
        ["unslop"],
        "slop in prose",
    ),
    (r"\b(commit|branch|rebase|squash|changelog entry|ship it|open a pr)\b", ["git-ship"], "shipping history"),
    (r"\b(readme|docs?|documentation|adr|api reference|architecture notes?)\b", ["luffy", "docs"], "documentation"),
    (
        r"\b(ui|ux|design|landing page|looks? (bad|ugly|generic)|css|layout|dashboard)\b",
        ["ui-critic"],
        "interface quality",
    ),
    (r"\b(plan|spec|requirements|roadmap|scope)\b(?! (\w+ ){0,2}tests?\b)", ["plan"], "planning"),
    (r"\b(long|multi.?session|overnight|autonomous|keep going|big build)\b", ["marathon"], "a long build"),
    (r"\b(handoff|hand off|save progress|context (is )?full|resume|pick up where)\b", ["handoff"], "continuity"),
    (r"\b(skill|SKILL\.md|agent skill)\b", ["skill-forge"], "skills"),
    (
        r"\b(understand|learn|onboard|explore|new to) (this |the )?(code ?base|project|repo)\b",
        ["luffy"],
        "learning a codebase",
    ),
    (
        r"\b(find|search for|is there) (a |an )?(library|package|tool|mcp|skill|repo|plugin)\b",
        ["daddy"],
        "finding an outside tool",
    ),
    (
        r"\bhow does\b|\bwhy (is|does|was|did) (this|it|the)\b|\bwalk me through\b|\bteach me\b"
        r"|\bwhere should (this|the|new) code go\b",
        ["explain"],
        "understanding code",
    ),
]


@dataclass
class Match:
    skill: str
    score: float
    reasons: list[str] = field(default_factory=list)


def tokens(text: str) -> set[str]:
    words = re.findall(r"[a-z0-9][a-z0-9+#.-]*", text.lower())
    return {w.strip(".-") for w in words if w not in STOPWORDS and len(w) > 2}


def read_descriptions(skills_dir: Path) -> dict[str, str]:
    descriptions = {}
    for skill_md in sorted(skills_dir.glob("*/SKILL.md")):
        text = skill_md.read_text(encoding="utf-8")
        match = re.search(r"^description:\s*(.+)$", text, re.M)
        if match:
            descriptions[skill_md.parent.name] = match.group(1)
    return descriptions


def route(request: str, skills_dir: Path = SKILLS_DIR) -> tuple[list[Match], list[str]]:
    """Return ranked matches and the suggested chain of skills."""
    descriptions = read_descriptions(skills_dir)
    scores: dict[str, Match] = {name: Match(name, 0.0) for name in descriptions}
    chain: list[str] = []

    for pattern, skills, why in INTENTS:
        if re.search(pattern, request, re.I):
            for position, skill in enumerate(skills):
                if skill not in scores:
                    continue
                scores[skill].score += 3.0 if position == len(skills) // 2 or len(skills) == 1 else 2.0
                scores[skill].reasons.append(why)
                if skill not in chain:
                    chain.append(skill)

    wanted = tokens(request)
    for name, description in descriptions.items():
        overlap = wanted & tokens(description)
        if overlap:
            scores[name].score += 0.5 * len(overlap)
            scores[name].reasons.append("matches: " + ", ".join(sorted(overlap)[:4]))

    ranked = sorted((m for m in scores.values() if m.score > 0), key=lambda m: (-m.score, m.skill))
    if not chain and ranked:
        chain = [ranked[0].skill]
    return ranked[:5], chain


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("request", nargs="+", help="what the user asked for")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--skills-dir", type=Path, default=SKILLS_DIR)
    args = parser.parse_args(argv)

    request = " ".join(args.request)
    ranked, chain = route(request, args.skills_dir)
    if args.json:
        print(json.dumps({"chain": chain, "matches": [asdict(m) for m in ranked]}, indent=2))
        return 0
    if not ranked:
        print("No installed skill fits. Look for an outside tool (see the daddy skill, step 4).")
        return 1
    print("Suggested chain: " + " -> ".join(chain))
    for match in ranked:
        print(f"  {match.skill:12} {match.score:4.1f}  {'; '.join(match.reasons)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
