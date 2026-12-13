#!/usr/bin/env python3
"""Keep a project's lessons: what worked, what broke, and how this project wants things done.

Usage:
    learn.py add "Run migrations with make db-migrate, not alembic directly" --kind command
    learn.py add "Snapshot tests fail on CI if TZ is unset; set TZ=UTC" --kind gotcha --root path/to/repo
    learn.py list [--kind KIND]
    learn.py prune [--max 60]

Lessons live in .luffy/lessons.md inside the project, one line each, so they travel with the
project and never change the toolkit. Adding a lesson that matches an existing one bumps its
count and date instead of adding a duplicate. The file stays capped so it is cheap to read at
the start of every session. Standard library only.
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from datetime import date
from pathlib import Path

KINDS = ("do", "avoid", "command", "gotcha", "preference")
DEFAULT_MAX = 60
SIMILAR = 0.75
HEADER = (
    "# Lessons\n\n"
    "Learned while working in this project. One line each, newest evidence wins.\n"
    "Edit or delete lines freely; `learn.py prune` keeps the list short.\n\n"
)
LINE = re.compile(r"^- \[(?P<kind>\w+)\] (?P<text>.+?) \(seen (?P<seen>\d+), last (?P<last>\d{4}-\d{2}-\d{2})\)\s*$")
WORD = re.compile(r"[a-z0-9_./-]+")


@dataclass
class Lesson:
    kind: str
    text: str
    seen: int
    last: str

    def line(self) -> str:
        return f"- [{self.kind}] {self.text} (seen {self.seen}, last {self.last})"


def path_for(root: Path) -> Path:
    return root / ".luffy" / "lessons.md"


def load(root: Path) -> list[Lesson]:
    target = path_for(root)
    if not target.is_file():
        return []
    lessons = []
    for raw in target.read_text(encoding="utf-8").splitlines():
        match = LINE.match(raw)
        if match:
            lessons.append(Lesson(match["kind"], match["text"], int(match["seen"]), match["last"]))
    return lessons


def save(root: Path, lessons: list[Lesson]) -> None:
    target = path_for(root)
    target.parent.mkdir(parents=True, exist_ok=True)
    body = "\n".join(lesson.line() for lesson in lessons)
    target.write_text(HEADER + body + ("\n" if body else ""), encoding="utf-8")


def words(text: str) -> set[str]:
    return set(WORD.findall(text.lower()))


def similarity(a: str, b: str) -> float:
    left, right = words(a), words(b)
    if not left or not right:
        return 0.0
    return len(left & right) / len(left | right)


def add(lessons: list[Lesson], kind: str, text: str, today: str) -> tuple[list[Lesson], bool]:
    """Return the new list and whether the lesson was new."""
    text = " ".join(text.split()).rstrip(".")
    for lesson in lessons:
        if lesson.kind == kind and similarity(lesson.text, text) >= SIMILAR:
            lesson.seen += 1
            lesson.last = today
            lesson.text = text  # the newest wording is usually the most precise
            return lessons, False
    lessons.append(Lesson(kind, text, 1, today))
    return lessons, True


def prune(lessons: list[Lesson], limit: int) -> list[Lesson]:
    """Keep the lessons seen most often, breaking ties by most recent, in their original order."""
    if len(lessons) <= limit:
        return lessons
    ranked = sorted(lessons, key=lambda item: (item.seen, item.last), reverse=True)[:limit]
    keep = {id(item) for item in ranked}
    return [item for item in lessons if id(item) in keep]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", default=".", help="project root (default: current directory)")
    commands = parser.add_subparsers(dest="command", required=True)
    adding = commands.add_parser("add", help="record a lesson")
    adding.add_argument("text")
    adding.add_argument("--kind", choices=KINDS, default="do")
    listing = commands.add_parser("list", help="print lessons")
    listing.add_argument("--kind", choices=KINDS)
    pruning = commands.add_parser("prune", help="cap the list")
    pruning.add_argument("--max", type=int, default=DEFAULT_MAX)
    args = parser.parse_args(argv)

    root = Path(args.root).resolve()
    lessons = load(root)
    if args.command == "add":
        if len(args.text.strip()) < 8:
            parser.error("a lesson needs at least a short sentence")
        lessons, new = add(lessons, args.kind, args.text, date.today().isoformat())
        save(root, prune(lessons, DEFAULT_MAX))
        print("Added." if new else "Already known; bumped its count.")
    elif args.command == "list":
        for lesson in lessons:
            if not args.kind or lesson.kind == args.kind:
                print(lesson.line())
    else:
        kept = prune(lessons, args.max)
        save(root, kept)
        print(f"Kept {len(kept)} of {len(lessons)}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
