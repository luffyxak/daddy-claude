#!/usr/bin/env python3
"""Run the same prompt again and again until the work is done, with a hard iteration cap.

Usage (the loop skill runs these):
    loop.py start "Make every test in tests/api pass" --max 20 --promise "ALL API TESTS PASS"
    loop.py status
    loop.py stop

As a Stop hook (registered in hooks.json) it reads the hook event from stdin. When a loop is
active in the project, it checks the last assistant message for <promise>TEXT</promise>. If the
promise is there, or the cap is reached, the loop ends. Otherwise it blocks the stop and feeds
the prompt back with the iteration number, so the next turn continues from the files and git
history the last one left.

State lives in .luffy/loop.md inside the project. DADDY_LOOP=off disables the hook.
Standard library only.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

STATE = Path(".luffy") / "loop.md"
DONE = Path(".luffy") / "loop-done.md"
DEFAULT_MAX = 20
HARD_MAX = 100
FIELD = re.compile(r"^(\w+):\s*(.*)$")


def state_path(root: Path) -> Path:
    return root / STATE


def write_state(root: Path, prompt: str, max_iterations: int, promise: str, iteration: int = 1) -> Path:
    path = state_path(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        f"---\niteration: {iteration}\nmax_iterations: {max_iterations}\npromise: {promise}\n---\n\n{prompt.strip()}\n",
        encoding="utf-8",
    )
    return path


def read_state(root: Path) -> dict | None:
    path = state_path(root)
    if not path.is_file():
        return None
    text = path.read_text(encoding="utf-8")
    parts = text.split("---", 2)
    if len(parts) < 3:
        return None
    fields = {}
    for line in parts[1].strip().splitlines():
        match = FIELD.match(line.strip())
        if match:
            fields[match[1]] = match[2].strip()
    try:
        return {
            "iteration": int(fields.get("iteration", "1")),
            "max_iterations": int(fields["max_iterations"]),
            "promise": fields.get("promise", ""),
            "prompt": parts[2].strip(),
        }
    except (KeyError, ValueError):
        return None


def finish(root: Path, reason: str) -> None:
    path = state_path(root)
    if path.is_file():
        done = root / DONE
        done.write_text(path.read_text(encoding="utf-8") + f"\nEnded: {reason}\n", encoding="utf-8")
        path.unlink()


def last_assistant_text(transcript: Path) -> str:
    """The text of the final assistant message in a Claude Code JSONL transcript."""
    try:
        lines = transcript.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return ""
    for line in reversed(lines):
        try:
            entry = json.loads(line)
        except ValueError:
            continue
        message = entry.get("message") if isinstance(entry, dict) else None
        role = (message or {}).get("role") or entry.get("type")
        if role != "assistant":
            continue
        content = (message or {}).get("content", "")
        if isinstance(content, str):
            return content
        return "\n".join(part.get("text", "") for part in content if isinstance(part, dict))
    return ""


def promise_kept(text: str, promise: str) -> bool:
    if not promise:
        return False
    found = re.findall(r"<promise>(.*?)</promise>", text, re.S)
    return any(" ".join(item.split()) == " ".join(promise.split()) for item in found)


def on_stop(event: dict) -> int:
    root = Path(event.get("cwd") or ".").resolve()
    state = read_state(root)
    if state is None:
        return 0
    transcript = event.get("transcript_path")
    if transcript and promise_kept(last_assistant_text(Path(transcript)), state["promise"]):
        finish(root, f"promise kept at iteration {state['iteration']}")
        return 0
    if state["iteration"] >= state["max_iterations"]:
        finish(root, f"reached max_iterations ({state['max_iterations']})")
        print(f"Loop stopped after {state['max_iterations']} iterations without the promise.", file=sys.stderr)
        return 0
    nxt = state["iteration"] + 1
    write_state(root, state["prompt"], state["max_iterations"], state["promise"], nxt)
    reason = (
        f"Loop iteration {nxt} of {state['max_iterations']}. Continue the task below from where the files and git "
        "history stand now. Check progress with real commands before claiming anything.\n"
        f"When, and only when, it is fully done and verified, end your reply with <promise>{state['promise']}</promise>. "
        "Do not write the promise to escape the loop.\n\n"
        f"{state['prompt']}"
    )
    print(json.dumps({"decision": "block", "reason": reason}))
    return 0


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        if os.environ.get("DADDY_LOOP", "on") == "off":
            return 0
        try:
            event = json.load(sys.stdin)
        except ValueError:
            return 0
        return on_stop(event if isinstance(event, dict) else {})

    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    start = sub.add_parser("start", help="start a loop in this project")
    start.add_argument("prompt")
    start.add_argument("--max", type=int, default=DEFAULT_MAX, help=f"iteration cap (1-{HARD_MAX})")
    start.add_argument("--promise", required=True, help="exact text that means the work is done")
    start.add_argument("--root", type=Path, default=Path("."))
    for name in ("status", "stop"):
        cmd = sub.add_parser(name)
        cmd.add_argument("--root", type=Path, default=Path("."))
    args = parser.parse_args(argv)
    root = args.root.resolve()

    if args.command == "start":
        if not 1 <= args.max <= HARD_MAX:
            print(f"--max must be between 1 and {HARD_MAX}.", file=sys.stderr)
            return 2
        if not args.prompt.strip() or not args.promise.strip():
            print("The prompt and the promise must not be empty.", file=sys.stderr)
            return 2
        path = write_state(root, args.prompt, args.max, args.promise.strip())
        print(f"Loop started: up to {args.max} iterations. State in {path.relative_to(root)}.")
        print(f"It ends when a reply contains <promise>{args.promise.strip()}</promise>.")
        return 0
    state = read_state(root)
    if args.command == "status":
        if state is None:
            print("No active loop.")
            return 1
        print(f"Active loop: iteration {state['iteration']} of {state['max_iterations']}, promise: {state['promise']}")
        return 0
    if state is None:
        print("No active loop.")
        return 1
    finish(root, "stopped by hand")
    print("Loop stopped.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
