#!/usr/bin/env python3
"""Pick the questions worth asking about a project, and keep the answers in .luffy/brief.md.

Usage:
    brief.py questions [ROOT] [--all] [--json]   # unanswered questions, most important first
    brief.py record ID "answer" [--root ROOT]    # save an answer (replaces an earlier one)
    brief.py assume ID [--root ROOT]             # save the question's default as an assumption
    brief.py show [ROOT]                         # print the brief; exit 1 when there is none

Questions depend on what the project is: a web UI gets asked about browsers and accessibility,
an API about its callers and auth, an empty folder about the stack. Without --all, only the
questions that change the most decisions are listed. Standard library only.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

QUICK = 8
SECTIONS = ("Goal", "Users", "Scope", "Data", "Integrations", "Quality", "Delivery", "Constraints")
ENTRY = re.compile(r"^- \[(?P<id>[a-z]+\.[a-z_]+)\] (?P<question>.+)$")
ANSWER = re.compile(r"^  (?P<label>Answer|Assumed): (?P<text>.*)$")


@dataclass
class Question:
    id: str
    section: str
    text: str
    why: str
    default: str
    weight: int
    applies: tuple[str, ...] = ()


# weight: how many later decisions the answer changes (higher is asked first).
# applies: project kinds that make the question relevant; empty means every project.
BANK: tuple[Question, ...] = (
    Question(
        "goal.problem",
        "Goal",
        "What problem does this solve, and for whom?",
        "Every later trade-off is judged against this.",
        "Unknown; ask before building anything large.",
        10,
    ),
    Question(
        "goal.success",
        "Goal",
        "How will you know it worked? Name one number or observable outcome.",
        "Turns 'done' into a check that can fail.",
        "The main user flow works end to end with no errors.",
        9,
    ),
    Question(
        "users.who",
        "Users",
        "Who uses it, and how many at the start and in a year?",
        "Sets scale, auth model and how polished the UI must be.",
        "A small group of known users; scale later.",
        8,
    ),
    Question(
        "scope.must",
        "Scope",
        "Which three things must work on day one?",
        "Defines the first milestone and what can wait.",
        "The single main flow only.",
        9,
    ),
    Question(
        "scope.not",
        "Scope",
        "What is explicitly out of scope for now?",
        "Stops scope creep and wasted work.",
        "Anything not in the must-have list.",
        7,
    ),
    Question(
        "scope.deadline",
        "Scope",
        "Is there a date it must ship by, and what happens if it slips?",
        "Decides between the quick path and the durable one.",
        "No hard date; prefer durable choices.",
        6,
    ),
    Question(
        "constraints.stack",
        "Constraints",
        "Is the language, framework or hosting already decided?",
        "Locked choices are not re-litigated.",
        "Use what the project already uses.",
        8,
        ("new project",),
    ),
    Question(
        "constraints.never",
        "Constraints",
        "What must never happen (data loss, downtime, a cost over some amount)?",
        "These become hard checks in the test and security plans.",
        "No data loss and no leaked secrets.",
        8,
    ),
    Question(
        "data.what",
        "Data",
        "What data does it store, and is any of it personal, financial or health data?",
        "Decides encryption, retention, access control and which laws apply.",
        "Basic account data only.",
        8,
    ),
    Question(
        "data.volume",
        "Data",
        "How much data, and how fast does it grow?",
        "Picks storage, indexing and whether pagination is needed now.",
        "Small; fits one database easily.",
        5,
        ("HTTP/RPC API", "data / ML", "background jobs"),
    ),
    Question(
        "integrations.external",
        "Integrations",
        "Which outside services must it talk to (payments, email, auth, AI)?",
        "Each one needs keys, failure handling and contract tests.",
        "None beyond what the code already uses.",
        6,
    ),
    Question(
        "integrations.auth",
        "Integrations",
        "How do people sign in, and are there roles with different rights?",
        "Auth and authorization shape every endpoint and screen.",
        "Email and password, one role.",
        7,
        ("web UI", "HTTP/RPC API", "mobile app", "new project"),
    ),
    Question(
        "users.devices",
        "Users",
        "Which browsers and screen sizes matter, and is accessibility required?",
        "Sets the browser test matrix and the accessibility bar.",
        "Current Chrome, Safari and Firefox; phone and laptop; WCAG AA.",
        5,
        ("web UI",),
    ),
    Question(
        "users.callers",
        "Users",
        "Who calls the API: your own frontend, partners, or the public?",
        "Decides versioning, rate limits, docs and contract tests.",
        "Only your own frontend.",
        6,
        ("HTTP/RPC API",),
    ),
    Question(
        "users.platforms",
        "Users",
        "Which mobile platforms and OS versions must work?",
        "Sets the device matrix and store requirements.",
        "Current iOS and Android, two versions back.",
        6,
        ("mobile app",),
    ),
    Question(
        "quality.tests",
        "Quality",
        "What level of testing do you expect: a smoke check, or every layer?",
        "Sizes the test plan.",
        "Unit tests for logic plus one end-to-end test of the main flow.",
        6,
    ),
    Question(
        "quality.ai",
        "Quality",
        "What should the AI feature never say or do, and how will you judge its answers?",
        "Becomes the eval set and the guardrail checks.",
        "No made-up facts; refuse out-of-scope asks.",
        7,
        ("LLM features",),
    ),
    Question(
        "delivery.where",
        "Delivery",
        "Where will it run, and what is the monthly budget for hosting?",
        "Picks the deploy target and what 'production ready' means.",
        "A managed platform on a free or small plan.",
        6,
    ),
    Question(
        "delivery.who",
        "Delivery",
        "Who maintains it after launch: you, a team, or a client?",
        "Decides how much docs, monitoring and handoff are needed.",
        "You, solo.",
        4,
    ),
    Question(
        "constraints.style",
        "Constraints",
        "Any example apps, designs or code you want it to look like?",
        "Gives the UI and code reviews a target.",
        "Follow the existing code and a clean, plain design.",
        3,
    ),
)


def load_kinds(root: Path) -> list[str]:
    """Project kinds from the test-plan skill's classifier, when the skills are installed together."""
    skills = Path(__file__).resolve().parents[2]
    detect = skills / "luffy" / "scripts" / "detect.py"
    planner = skills / "test-plan" / "scripts" / "plan_tests.py"
    if not (detect.is_file() and planner.is_file()):
        return []
    modules = []
    for name, path in (("brief_detect", detect), ("brief_plan", planner)):
        spec = importlib.util.spec_from_file_location(name, path)
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        spec.loader.exec_module(module)
        modules.append(module)
    detect_mod, plan_mod = modules
    facts = detect_mod.profile(root)
    if not facts.get("languages"):
        return ["new project"]
    return plan_mod.kinds_of(facts, plan_mod.features(facts))


def brief_path(root: Path) -> Path:
    return root / ".luffy" / "brief.md"


def load_answers(root: Path) -> dict[str, tuple[str, str]]:
    """Map of question id to (label, text) from an existing brief."""
    target = brief_path(root)
    if not target.is_file():
        return {}
    answers: dict[str, tuple[str, str]] = {}
    current = None
    for line in target.read_text(encoding="utf-8").splitlines():
        entry = ENTRY.match(line)
        if entry:
            current = entry["id"]
            continue
        answer = ANSWER.match(line)
        if answer and current:
            answers[current] = (answer["label"], answer["text"])
            current = None
    return answers


def pending(kinds: list[str], answers: dict[str, tuple[str, str]], everything: bool) -> list[Question]:
    relevant = [q for q in BANK if not q.applies or set(q.applies) & set(kinds)]
    open_questions = [q for q in relevant if q.id not in answers]
    # A question that exists only for this kind of project is more telling than a generic one.
    open_questions.sort(key=lambda q: (-(q.weight + (2 if q.applies else 0)), BANK.index(q)))
    return open_questions if everything else open_questions[:QUICK]


def find(question_id: str) -> Question:
    for question in BANK:
        if question.id == question_id:
            return question
    known = ", ".join(q.id for q in BANK)
    raise SystemExit(f"Unknown question id {question_id!r}. Known ids: {known}")


def write(root: Path, answers: dict[str, tuple[str, str]]) -> Path:
    lines = [
        "# Project brief",
        "",
        "Answers from the grill-me skill. Skills read this before planning. Edit freely; keep the `- [id]` lines.",
        "",
    ]
    for section in SECTIONS:
        rows = [q for q in BANK if q.section == section and q.id in answers]
        if not rows:
            continue
        lines += [f"## {section}", ""]
        for question in rows:
            label, text = answers[question.id]
            lines += [f"- [{question.id}] {question.text}", f"  {label}: {text}"]
        lines.append("")
    target = brief_path(root)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    return target


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    ask = sub.add_parser("questions", help="list unanswered questions")
    ask.add_argument("root", nargs="?", default=".")
    ask.add_argument("--all", action="store_true", help="every relevant question, not only the top ones")
    ask.add_argument("--json", action="store_true")
    record = sub.add_parser("record", help="save an answer")
    record.add_argument("id")
    record.add_argument("answer")
    record.add_argument("--root", default=".")
    assume = sub.add_parser("assume", help="save the default answer as an assumption")
    assume.add_argument("id")
    assume.add_argument("--root", default=".")
    show = sub.add_parser("show", help="print the brief")
    show.add_argument("root", nargs="?", default=".")
    args = parser.parse_args(argv)

    if args.command == "questions":
        root = Path(args.root).resolve()
        kinds = load_kinds(root)
        questions = pending(kinds, load_answers(root), args.all)
        if args.json:
            json.dump({"kinds": kinds, "questions": [asdict(q) for q in questions]}, sys.stdout, indent=2)
            print()
            return 0
        if not questions:
            print("Every relevant question has an answer in .luffy/brief.md.")
            return 0
        print(f"Project kinds: {', '.join(kinds) or 'unknown'}")
        for number, question in enumerate(questions, 1):
            print(f"{number}. [{question.id}] {question.text}")
            print(f"   why: {question.why}")
            print(f"   default if skipped: {question.default}")
        return 0

    if args.command == "show":
        target = brief_path(Path(args.root).resolve())
        if not target.is_file():
            print("No brief yet. Run the grill-me skill to make one.", file=sys.stderr)
            return 1
        print(target.read_text(encoding="utf-8"), end="")
        return 0

    root = Path(args.root).resolve()
    question = find(args.id)
    answers = load_answers(root)
    if args.command == "record":
        text = " ".join(args.answer.split())
        if not text:
            raise SystemExit("The answer is empty. Use `assume` to keep the default instead.")
        answers[question.id] = ("Answer", text)
    else:
        answers[question.id] = ("Assumed", question.default)
    target = write(root, answers)
    print(f"Saved [{question.id}] to {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
