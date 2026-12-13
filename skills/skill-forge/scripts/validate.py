#!/usr/bin/env python3
"""Validate Agent Skill folders.

Usage:
    validate.py PATH [PATH ...]   # a skill folder, or a folder of skill folders
    validate.py --json PATH

Exit code 0 when no errors were found, 1 otherwise. Warnings do not fail.
Standard library only.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
NAME_MAX = 64
DESCRIPTION_MAX = 1024
DESCRIPTION_MIN = 40
BODY_MAX_LINES = 500
ALLOWED_KEYS = {"name", "description", "license", "allowed-tools", "metadata", "compatibility"}
USE_WHEN_RE = re.compile(r"\buse (when|for|before|after|whenever)\b", re.IGNORECASE)
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")


@dataclass
class Issue:
    skill: str
    level: str
    message: str


def parse_frontmatter(text: str) -> tuple[dict[str, str] | None, str]:
    """Return (frontmatter, body). Supports flat `key: value` YAML, which is all SKILL.md needs."""
    if not text.startswith("---\n"):
        return None, text
    end = text.find("\n---", 4)
    if end == -1:
        return None, text
    block = text[4:end]
    body = text[end + 4 :].lstrip("\n")
    data: dict[str, str] = {}
    current = None
    for line in block.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line[0] in " \t" and current:
            data[current] = (data[current] + " " + line.strip()).strip()
            continue
        key, sep, value = line.partition(":")
        if not sep:
            continue
        current = key.strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        data[current] = value
    return data, body


def check_skill(folder: Path) -> list[Issue]:
    label = folder.name
    issues: list[Issue] = []

    def error(message: str) -> None:
        issues.append(Issue(label, "error", message))

    def warn(message: str) -> None:
        issues.append(Issue(label, "warning", message))

    skill_md = folder / "SKILL.md"
    if not skill_md.is_file():
        error("missing SKILL.md")
        return issues

    text = skill_md.read_text(encoding="utf-8")
    meta, body = parse_frontmatter(text)
    if meta is None:
        error("SKILL.md must start with a --- frontmatter block")
        return issues

    name = meta.get("name", "")
    if not name:
        error("frontmatter is missing 'name'")
    else:
        if not NAME_RE.match(name):
            error(f"name '{name}' must be lowercase letters, digits and single hyphens")
        if len(name) > NAME_MAX:
            error(f"name is {len(name)} characters; the limit is {NAME_MAX}")
        if name != folder.name:
            error(f"name '{name}' does not match folder '{folder.name}'")

    description = meta.get("description", "")
    if not description:
        error("frontmatter is missing 'description'")
    else:
        if len(description) > DESCRIPTION_MAX:
            error(f"description is {len(description)} characters; the limit is {DESCRIPTION_MAX}")
        if len(description) < DESCRIPTION_MIN:
            warn("description is very short; say what the skill does and when to use it")
        if not USE_WHEN_RE.search(description):
            warn("description does not say when to use the skill ('Use when ...')")
        if "<" in description or ">" in description:
            error("description must not contain angle brackets")

    for key in meta:
        if key not in ALLOWED_KEYS:
            warn(f"unknown frontmatter key '{key}'")

    body_lines = body.count("\n") + 1
    if body_lines > BODY_MAX_LINES:
        warn(f"SKILL.md body is {body_lines} lines; move detail into references/ (aim for under {BODY_MAX_LINES})")

    for target in LINK_RE.findall(_strip_code(body)):
        if re.match(r"^[a-z]+:", target) or target.startswith("#"):
            continue
        path = target.split("#", 1)[0]
        if path and not (folder / path).exists():
            error(f"link target does not exist: {target}")

    return issues


def _strip_code(markdown: str) -> str:
    """Drop fenced code blocks and inline code so example links are not checked."""
    without_fences = re.sub(r"```.*?```", "", markdown, flags=re.DOTALL)
    return re.sub(r"`[^`]*`", "", without_fences)


def find_skills(path: Path) -> list[Path]:
    if (path / "SKILL.md").is_file():
        return [path]
    return sorted(child for child in path.iterdir() if child.is_dir() and not child.name.startswith("."))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--json", action="store_true", help="print issues as JSON")
    args = parser.parse_args(argv)

    folders: list[Path] = []
    for path in args.paths:
        if not path.is_dir():
            print(f"not a directory: {path}", file=sys.stderr)
            return 1
        folders.extend(find_skills(path))

    issues = [issue for folder in folders for issue in check_skill(folder)]
    errors = [issue for issue in issues if issue.level == "error"]

    if args.json:
        print(json.dumps({"skills": len(folders), "issues": [asdict(i) for i in issues]}, indent=2))
    else:
        for issue in issues:
            print(f"{issue.level:7} {issue.skill}: {issue.message}")
        print(f"{len(folders)} skill(s) checked, {len(errors)} error(s), {len(issues) - len(errors)} warning(s)")

    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
