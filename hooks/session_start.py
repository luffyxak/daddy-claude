#!/usr/bin/env python3
"""SessionStart hook: point the agent at project context that daddy-claude skills left behind.

Prints a few lines to stdout, which Claude Code adds to the session context. Prints nothing
when there is nothing to say. Never fails the session.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

DETECT = Path(__file__).resolve().parent.parent / "skills" / "luffy" / "scripts" / "detect.py"
HANDOFFS = (".marathon/handoff.md", ".daddy/handoff.md", ".daddy/handoff-auto.md")


def profile_status(root: Path) -> str | None:
    if not (root / ".luffy" / "profile.md").is_file():
        return None
    try:
        result = subprocess.run(
            [sys.executable, str(DETECT), str(root), "--check"],
            capture_output=True,
            text=True,
            timeout=10,
        )
    except (OSError, subprocess.TimeoutExpired):
        return "This project has a Luffy profile at .luffy/profile.md. Read it before changing code."
    if result.returncode == 0:
        return "This project has a current Luffy profile at .luffy/profile.md. Read it before changing code."
    return (
        "This project has a Luffy profile at .luffy/profile.md, but manifests or CI changed since it was written. "
        "Refresh it with the luffy skill before relying on it."
    )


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
    for rel in HANDOFFS:
        if (root / rel).is_file():
            lines.append(
                f"A handoff note exists at {rel}. Read it and check it against git before continuing earlier work."
            )
            break
    if lines:
        print("daddy-claude:\n- " + "\n- ".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
