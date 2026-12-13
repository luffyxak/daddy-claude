#!/usr/bin/env python3
"""Recap what you got done in a repository over a time window, from git.

Usage:
    recap.py                      # your commits in the last 7 days
    recap.py --since "yesterday"
    recap.py --since 2026-12-01 --until 2026-12-08 --all-authors
    recap.py --json

Groups commits by day and by the area of the code they touched, lists branches with work
in the window that are not merged into the default branch, and points at the handoff note
and lessons if the project has them. Reads git only; changes nothing. Standard library only.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, field
from pathlib import Path

HANDOFFS = (".marathon/handoff.md", ".daddy/handoff.md", ".daddy/handoff-auto.md")
CONTAINERS = {"src", "lib", "app", "packages", "apps", "services", "skills", "cmd", "internal"}
SEP = "\x1f"


@dataclass
class Commit:
    sha: str
    day: str
    subject: str
    files: list[str] = field(default_factory=list)


def git(root: Path, *args: str) -> str:
    result = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "git failed")
    return result.stdout


def area(path: str) -> str:
    """The part of the tree a file belongs to: its top folder, or two levels inside src-like folders."""
    parts = path.split("/")
    if len(parts) == 1:
        return "(root)"
    if parts[0] in CONTAINERS and len(parts) > 2:
        return "/".join(parts[:2])
    return parts[0]


def commits(root: Path, since: str, until: str | None, author: str | None) -> list[Commit]:
    fmt = f"--pretty=format:@@{SEP}%h{SEP}%ad{SEP}%s"
    args = ["log", "--no-merges", f"--since={since}", "--date=short", fmt, "--name-only"]
    if until:
        args.append(f"--until={until}")
    if author:
        args.append(f"--author={author}")
    found: list[Commit] = []
    for line in git(root, *args).splitlines():
        if line.startswith("@@" + SEP):
            _, sha, day, subject = line.split(SEP, 3)
            found.append(Commit(sha, day, subject))
        elif line.strip() and found:
            found[-1].files.append(line.strip())
    return found


def resolves(root: Path, *args: str) -> str | None:
    """Output of a git command, or None when git says the ref does not exist."""
    try:
        return git(root, *args).strip()
    except RuntimeError:
        return None


def default_branch(root: Path) -> str | None:
    remote = resolves(root, "symbolic-ref", "--short", "refs/remotes/origin/HEAD")
    if remote:
        return remote
    return next(
        (name for name in ("main", "master", "trunk") if resolves(root, "rev-parse", "--verify", "--quiet", name)), None
    )


def open_branches(root: Path, since: str) -> list[dict]:
    base = default_branch(root)
    if base is None:
        return []
    out = git(root, "for-each-ref", "refs/heads", f"--format=%(refname:short){SEP}%(committerdate:short)")
    branches = []
    for line in out.splitlines():
        name, day = line.split(SEP)
        if name == base or base.endswith("/" + name):
            continue
        try:
            ahead = int(git(root, "rev-list", "--count", f"--since={since}", f"{base}..{name}").strip())
        except RuntimeError:
            continue
        if ahead:
            branches.append({"branch": name, "last": day, "unmerged_commits": ahead})
    return branches


def recap(root: Path, since: str, until: str | None, all_authors: bool) -> dict:
    author = None
    if not all_authors:
        try:
            author = git(root, "config", "user.email").strip() or None
        except RuntimeError:
            author = None
    found = commits(root, since, until, author)
    by_day: dict[str, list[str]] = defaultdict(list)
    areas: Counter[str] = Counter()
    for commit in found:
        by_day[commit.day].append(f"{commit.subject} ({commit.sha})")
        for name in {area(f) for f in commit.files}:
            areas[name] += 1
    lessons = root / ".luffy" / "lessons.md"
    return {
        "window": {"since": since, "until": until or "now"},
        "author": author or "all authors",
        "commit_count": len(found),
        "days": dict(sorted(by_day.items(), reverse=True)),
        "areas": areas.most_common(8),
        "open_branches": open_branches(root, since),
        "handoff_notes": [rel for rel in HANDOFFS if (root / rel).is_file()],
        "lessons_file": ".luffy/lessons.md" if lessons.is_file() else None,
        "commits": [asdict(c) for c in found],
    }


def render(data: dict) -> str:
    lines = [f"# Recap: {data['commit_count']} commits since {data['window']['since']} ({data['author']})", ""]
    if not data["commit_count"]:
        lines += ["No commits in this window.", ""]
    if data["areas"]:
        lines += ["Areas touched: " + ", ".join(f"{name} ({count})" for name, count in data["areas"]), ""]
    for day, subjects in data["days"].items():
        lines.append(f"## {day}")
        lines.extend(f"- {subject}" for subject in subjects)
        lines.append("")
    if data["open_branches"]:
        lines.append("## Not merged yet")
        for branch in data["open_branches"]:
            lines.append(f"- {branch['branch']}: {branch['unmerged_commits']} commits, last {branch['last']}")
        lines.append("")
    if data["handoff_notes"]:
        lines.append("Handoff note: " + ", ".join(data["handoff_notes"]))
    if data["lessons_file"]:
        lines.append(f"Lessons: {data['lessons_file']}")
    return "\n".join(lines).rstrip() + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--since", default="7 days ago")
    parser.add_argument("--until")
    parser.add_argument("--all-authors", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    try:
        data = recap(args.root.resolve(), args.since, args.until, args.all_authors)
    except RuntimeError as error:
        print(f"recap: {error}", file=sys.stderr)
        return 2
    if args.json:
        data.pop("commits")
        print(json.dumps(data, indent=2))
    else:
        print(render(data), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
