#!/usr/bin/env python3
"""PreToolUse hook for Bash: block a short list of commands that are destructive and rarely intended.

Reads the hook payload from stdin. Exit 2 with a reason on stderr blocks the command and
shows the reason to the agent. Any other problem (bad JSON, unexpected payload) allows the
command, so the guard can never wedge a session. Set DADDY_GUARD=off to disable.
"""

from __future__ import annotations

import json
import os
import re
import sys

HOME_OR_ROOT = r"(?:/|/\*|~|~/|~/\*|\$HOME|\$HOME/|\$HOME/\*|\$\{HOME\}|\.\.?/?\*?|\*)"

RULES: list[tuple[str, re.Pattern[str], str]] = [
    (
        "rm-root",
        re.compile(
            r"\brm\s+(?:-[a-zA-Z]*\s+)*-(?:[a-zA-Z]*r[a-zA-Z]*f|[a-zA-Z]*f[a-zA-Z]*r)[a-zA-Z]*\s+(?:-[a-zA-Z-]+\s+)*"
            + HOME_OR_ROOT
            + r"(?:\s|;|&|\||$)"
        ),
        "recursive force delete of the filesystem root, home directory or current tree",
    ),
    (
        "force-push",
        re.compile(r"\bgit\s+push\b(?=[^;&|]*\s(?:--force(?!-with-lease)(?:\s|=|$)|-[a-zA-Z]*f[a-zA-Z]*(?:\s|$)))"),
        "force push without a lease can overwrite other people's commits; use --force-with-lease",
    ),
    (
        "pipe-to-shell",
        re.compile(r"\b(?:curl|wget)\b[^|;&]*\|\s*(?:sudo\s+)?(?:ba|z|da)?sh\b"),
        "piping a download straight into a shell runs unreviewed code; download, read, then run",
    ),
    (
        "disk-format",
        re.compile(
            r"\b(?:mkfs(?:\.\w+)?\s|dd\s[^;&|]*\bof=/dev/(?:sd|nvme|disk|hd)|>\s*/dev/(?:sd|nvme|disk)[a-z0-9]*\b)"
        ),
        "writes directly to a disk device",
    ),
    (
        "fork-bomb",
        re.compile(r":\(\)\s*\{\s*:\s*\|\s*:\s*&\s*\}\s*;\s*:"),
        "fork bomb",
    ),
    (
        "chmod-root",
        re.compile(r"\bchmod\s+(?:-[a-zA-Z]*R[a-zA-Z]*\s+)777\s+/(?:\s|$)"),
        "makes the whole filesystem world-writable",
    ),
]


def check(command: str) -> tuple[str, str] | None:
    for rule_id, pattern, reason in RULES:
        if pattern.search(command):
            return rule_id, reason
    return None


def main() -> int:
    if os.environ.get("DADDY_GUARD", "").lower() == "off":
        return 0
    try:
        payload = json.load(sys.stdin)
        command = payload.get("tool_input", {}).get("command", "")
    except (ValueError, AttributeError):
        return 0
    if not isinstance(command, str) or not command:
        return 0
    hit = check(command)
    if hit is None:
        return 0
    rule_id, reason = hit
    print(
        f"daddy-claude guard blocked this command ({rule_id}): {reason}. "
        "If the user explicitly wants it, ask them to run it themselves or set DADDY_GUARD=off.",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    sys.exit(main())
