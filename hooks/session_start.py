#!/usr/bin/env python3
"""SessionStart hook: point the agent at project context that daddy-claude skills left behind.

Prints a few lines to stdout, which Claude Code adds to the session context. Prints nothing
when there is nothing to say. Never fails the session.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

DETECT = Path(__file__).resolve().parent.parent / "skills" / "luffy" / "scripts" / "detect.py"
MAX_LESSONS = 15
LESSON = re.compile(r"^- \[(?P<kind>\w+)\] (?P<text>.+?) \(seen (?P<seen>\d+), last (?P<last>[\d-]+)\)")
HANDOFFS = (".marathon/handoff.md", ".daddy/handoff.md", ".daddy/handoff-auto.md")


def profile_status(root: Path) -> str | None:
    """Report the profile, refreshing it in place when manifests or CI changed since it was written."""
    if not (root / ".luffy" / "profile.md").is_file():
        return None
    try:
        check = subprocess.run([sys.executable, str(DETECT), str(root), "--check"], capture_output=True, timeout=10)
        if check.returncode == 0:
            return "This project has a current Luffy profile at .luffy/profile.md. Read it before changing code."
        if os.environ.get("DADDY_AUTOREFRESH", "on") != "off":
            refresh = subprocess.run(
                [sys.executable, str(DETECT), str(root), "--write"], capture_output=True, timeout=20
            )
            if refresh.returncode == 0:
                return (
                    "The Luffy profile at .luffy/profile.md was refreshed because manifests or CI changed. "
                    "Read it, and check that its Judgment section still holds."
                )
    except (OSError, subprocess.TimeoutExpired):
        return "This project has a Luffy profile at .luffy/profile.md. Read it before changing code."
    return (
        "This project has a Luffy profile at .luffy/profile.md, but manifests or CI changed since it was written. "
        "Refresh it with the luffy skill before relying on it."
    )


def lessons(root: Path) -> list[str]:
    """The most-confirmed lessons from .luffy/lessons.md, so the session starts with them."""
    target = root / ".luffy" / "lessons.md"
    if not target.is_file():
        return []
    found = []
    for line in target.read_text(encoding="utf-8").splitlines():
        match = LESSON.match(line)
        if match:
            found.append((int(match["seen"]), match["last"], f"[{match['kind']}] {match['text']}"))
    found.sort(reverse=True)
    return [text for _, _, text in found[:MAX_LESSONS]]


def brief_and_loop(root: Path) -> list[str]:
    """Point at the grill-me brief and any loop that is still running."""
    lines = []
    if (root / ".luffy" / "brief.md").is_file():
        lines.append(
            "A project brief from grill-me exists at .luffy/brief.md. Read it before planning; "
            "lines marked Assumed are guesses the user has not confirmed."
        )
    loop = root / ".luffy" / "loop.md"
    if loop.is_file():
        match = re.search(
            r"^iteration:\s*(\d+).*?^max_iterations:\s*(\d+)", loop.read_text(encoding="utf-8"), re.M | re.S
        )
        where = f" (iteration {match[1]} of {match[2]})" if match else ""
        lines.append(
            f"A loop is active{where}; its prompt is in .luffy/loop.md. "
            "Continue it, or stop it with the loop skill's `loop.py stop`."
        )
    return lines


def main() -> int:
    try:
        payload = json.load(sys.stdin)
        root = Path(payload.get("cwd") or ".").resolve()
    except (ValueError, AttributeError):
        root = Path.cwd()

    lines = []
    status = profile_status(root)
    if status:
        lines.append(status)
    lines.extend(brief_and_loop(root))
    for rel in HANDOFFS:
        if (root / rel).is_file():
            lines.append(
                f"A handoff note exists at {rel}. Read it and check it against git before continuing earlier work."
            )
            break
    learned = lessons(root)
    if learned:
        lines.append(
            "Lessons from earlier sessions in this project (.luffy/lessons.md):\n  - " + "\n  - ".join(learned)
        )
    if lines:
        print("daddy-claude:\n- " + "\n- ".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
