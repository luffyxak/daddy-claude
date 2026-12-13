#!/usr/bin/env python3
"""PreCompact hook: save the git state to .daddy/handoff-auto.md before the context is compacted.

The note gives the next context a factual starting point even if no handoff was written by
hand. It records only what git reports; the handoff skill covers decisions and next steps.
Never fails the session.
"""

from __future__ import annotations

import datetime as dt
import json
import subprocess
import sys
from pathlib import Path


def git(root: Path, *args: str) -> str:
    try:
        result = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return ""
    return result.stdout.strip() if result.returncode == 0 else ""


def exclude_locally(root: Path, entry: str) -> None:
    git_dir = git(root, "rev-parse", "--git-dir")
    if not git_dir:
        return
    exclude = (root / git_dir / "info" / "exclude").resolve()
    try:
        exclude.parent.mkdir(parents=True, exist_ok=True)
        current = exclude.read_text(encoding="utf-8") if exclude.exists() else ""
        if entry not in current.splitlines():
            with exclude.open("a", encoding="utf-8") as handle:
                handle.write(("" if current.endswith("\n") or not current else "\n") + entry + "\n")
    except OSError:
        return  # The exclude entry is a convenience; compaction must not fail over it.


def main() -> int:
    try:
        payload = json.load(sys.stdin)
        root = Path(payload.get("cwd") or ".").resolve()
    except (ValueError, AttributeError):
        root = Path.cwd()

    if not git(root, "rev-parse", "--is-inside-work-tree"):
        return 0

    sections = [
        "# Automatic handoff (git state before compaction)",
        f"Saved: {dt.datetime.now().astimezone().isoformat(timespec='minutes')}",
        f"Branch: {git(root, 'branch', '--show-current') or '(detached)'}",
        "",
        "## Uncommitted changes",
        "```",
        git(root, "status", "--short") or "(clean)",
        "```",
        "",
        "## Diff summary",
        "```",
        git(root, "diff", "HEAD", "--stat") or "(none)",
        "```",
        "",
        "## Recent commits",
        "```",
        git(root, "log", "--oneline", "-10") or "(none)",
        "```",
        "",
        "Write decisions, dead ends and the next step in .daddy/handoff.md (see the handoff skill).",
    ]
    target = root / ".daddy"
    try:
        target.mkdir(exist_ok=True)
        (target / "handoff-auto.md").write_text("\n".join(sections) + "\n", encoding="utf-8")
    except OSError:
        return 0
    exclude_locally(root, ".daddy/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
