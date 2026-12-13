#!/usr/bin/env python3
"""Explain what every daddy-claude skill, agent and hook does, with example prompts.

Usage:
    explain.py                 # everything, grouped, one line each
    explain.py luffy           # one skill, agent or hook in detail, with examples
    explain.py --ask "my tests are slow"   # which skills fit a request (uses the router)
    explain.py --check         # exit 1 if a skill lacks a group or examples (used by tests)

Reads the installed SKILL.md files and agents/*.md, so skills added later show up too.
Example prompts live in ../references/examples.md. Standard library only.
"""

from __future__ import annotations

import argparse
import importlib.util
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
SKILLS_DIR = HERE.parents[2]
REPO = SKILLS_DIR.parent
AGENTS_DIR = REPO / "agents"
EXAMPLES = HERE.parents[1] / "references" / "examples.md"
ROUTER = SKILLS_DIR / "daddy" / "scripts" / "route.py"

GROUPS: list[tuple[str, list[str]]] = [
    ("Start here", ["daddy", "help", "grill-me", "luffy"]),
    ("Gears (pick how much rigor)", ["gear-2nd", "gear-3rd", "gear-4th", "gear-5th"]),
    ("Plan and build", ["plan", "sharpen", "tdd", "marathon", "loop", "arena"]),
    ("Understand", ["explain", "recall"]),
    (
        "Check and fix",
        ["verify", "debug", "review", "challenge", "blast-radius", "security", "perf", "test-plan", "ci-fix"],
    ),
    ("Ship", ["git-ship", "launch", "handoff"]),
    ("Clean code and writing", ["refactor", "deslop", "unslop", "docs", "ui-critic"]),
    ("Learn and improve", ["reflect", "correct", "agent-ready", "skill-forge"]),
]

HOOKS = {
    "guard_bash": "Before every shell command: blocks a short list of destructive commands. DADDY_GUARD=off disables it.",
    "slop": "After every edit: flags AI slop in the edited file. DADDY_SLOP=off, warn or strict.",
    "session_start": "At session start: points at the project profile, brief, lessons, handoff note and any active loop.",
    "pre_compact": "Before the context is compacted: writes a fallback handoff note with git state.",
    "loop": "When the agent tries to stop during a loop: feeds the prompt back until the done promise or the cap.",
}


def frontmatter(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    block = text.split("---", 2)[1] if text.startswith("---") else ""
    fields = {}
    for line in block.splitlines():
        match = re.match(r"^(\w[\w-]*):\s*(.*)$", line)
        if match:
            fields[match[1]] = match[2].strip()
    return fields


def skills() -> dict[str, str]:
    return {p.parent.name: frontmatter(p).get("description", "") for p in sorted(SKILLS_DIR.glob("*/SKILL.md"))}


def agents() -> dict[str, str]:
    if not AGENTS_DIR.is_dir():
        return {}
    return {p.stem: frontmatter(p).get("description", "") for p in sorted(AGENTS_DIR.glob("*.md"))}


def examples() -> dict[str, list[str]]:
    """Example prompts per name, from '## name' sections of quoted bullet lines."""
    found: dict[str, list[str]] = {}
    current = None
    if not EXAMPLES.is_file():
        return found
    for line in EXAMPLES.read_text(encoding="utf-8").splitlines():
        heading = re.match(r"^##\s+`?([\w-]+)`?\s*$", line)
        if heading:
            current = heading[1]
            found[current] = []
        elif current and line.startswith("- "):
            found[current].append(line[2:].strip())
    return found


def short(description: str) -> str:
    """First sentence of a description, without the trigger list."""
    first = re.split(r"(?<=[.!?])\s", description, maxsplit=1)[0]
    return first if len(first) <= 140 else first[:137].rsplit(" ", 1)[0] + "..."


def overview() -> str:
    found = skills()
    lines = ["daddy-claude: what each piece does. Run `explain.py NAME` for details and examples.", ""]
    placed = set()
    for title, names in GROUPS:
        lines.append(f"{title}:")
        for name in names:
            if name in found:
                lines.append(f"  {name:13} {short(found[name])}")
                placed.add(name)
        lines.append("")
    extra = sorted(set(found) - placed)
    if extra:
        lines.append("Other skills:")
        lines.extend(f"  {name:13} {short(found[name])}" for name in extra)
        lines.append("")
    lines.append("Agents (helpers the skills call):")
    lines.extend(f"  {name:17} {short(text)}" for name, text in agents().items())
    lines.append("")
    lines.append("Hooks (run on their own):")
    lines.extend(f"  {name:14} {text}" for name, text in HOOKS.items())
    return "\n".join(lines)


def group_of(name: str) -> str | None:
    return next((title for title, names in GROUPS if name in names), None)


def detail(name: str) -> str | None:
    name = name.lower().removesuffix(".py")
    found_skills, found_agents = skills(), agents()
    prompts = examples().get(name, [])
    if name in found_skills:
        lines = [f"{name} (skill, {group_of(name) or 'other'})", "", found_skills[name]]
        location = f"skills/{name}/SKILL.md"
    elif name in found_agents:
        lines = [f"{name} (agent)", "", found_agents[name]]
        location = f"agents/{name}.md"
    elif name in HOOKS:
        lines = [f"{name} (hook)", "", HOOKS[name]]
        location = "hooks/hooks.json"
    else:
        return None
    if name in HOOKS and name in found_skills:
        lines += ["", f"Its hook: {HOOKS[name]}"]
    if prompts:
        lines += ["", "Try saying:"] + [f"  - {prompt}" for prompt in prompts]
    lines += ["", f"Full instructions: {location}"]
    return "\n".join(lines)


def suggest(request: str) -> str:
    spec = importlib.util.spec_from_file_location("route", ROUTER)
    module = importlib.util.module_from_spec(spec)
    sys.modules["route"] = module
    spec.loader.exec_module(module)
    ranked, chain = module.route(request, SKILLS_DIR)
    if not ranked:
        return "No skill fits that directly. Start with `daddy` and describe the goal."
    found = skills()
    lines = ["Suggested order: " + " -> ".join(chain), ""]
    for name in chain:
        lines.append(f"  {name:13} {short(found.get(name, ''))}")
    return "\n".join(lines)


def check() -> list[str]:
    problems = []
    grouped = {name for _, names in GROUPS for name in names}
    found = skills()
    prompts = examples()
    for name in found:
        if name not in grouped:
            problems.append(f"{name}: not in any group in explain.py")
        if len(prompts.get(name, [])) < 2:
            problems.append(f"{name}: needs at least two example prompts in references/examples.md")
    for name in grouped - set(found):
        problems.append(f"{name}: listed in a group but no such skill")
    for name in agents():
        if not prompts.get(name):
            problems.append(f"{name}: agent has no example in references/examples.md")
    return problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("name", nargs="?", help="a skill, agent or hook to explain")
    parser.add_argument("--ask", help="describe what you want; get the skills that fit")
    parser.add_argument("--check", action="store_true", help="verify every skill has a group and examples")
    args = parser.parse_args(argv)

    if args.check:
        problems = check()
        for problem in problems:
            print(problem)
        if not problems:
            print(f"ok: {len(skills())} skills and {len(agents())} agents documented")
        return 1 if problems else 0
    if args.ask:
        print(suggest(args.ask))
        return 0
    if args.name:
        text = detail(args.name)
        if text is None:
            print(f"Nothing called {args.name!r}. Run explain.py with no arguments to see everything.")
            return 1
        print(text)
        return 0
    print(overview())
    return 0


if __name__ == "__main__":
    sys.exit(main())
