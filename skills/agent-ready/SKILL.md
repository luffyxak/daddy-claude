---
name: agent-ready
description: Score how well a coding agent can work in a repository without asking for help (written instructions, one-command setup and tests, lint and type checks, CI, documented environment variables, pinned dependencies, file sizes, and for command-line tools --json output and no prompts), then make the highest-value fixes. Use for "is this repo agent friendly", "set this repo up for Claude", "why does the agent keep getting stuck here", or before handing a repo to long autonomous work.
---

# Agent ready

An agent in a repo knows only what the files tell it. If the test command lives in someone's head, the agent guesses. If nothing checks types, wrong code looks fine until it runs. This skill measures those gaps and closes the ones that matter.

## 1. Score

```bash
python3 <this-skill-dir>/scripts/agent_ready.py .          # report and top fixes
python3 <this-skill-dir>/scripts/agent_ready.py . --json   # for tooling
python3 <this-skill-dir>/scripts/agent_ready.py . --min 70 # CI gate
```

The script only reads files. It checks:

| Check | Why an agent needs it |
|---|---|
| AGENTS.md or CLAUDE.md | Commands and rules it cannot infer |
| README setup section | How to get from clone to running |
| One test command | A single way to know it broke nothing |
| One setup command | A fresh clone that works without guessing |
| Linter config | Fast feedback on style and common bugs |
| Type checking | Wrong code fails before it runs |
| CI | The same checks run for every change |
| `.env.example` | Every variable the code reads, with dummy values |
| Lockfile | The same dependency versions CI uses |
| File size | Long files get read partially and misunderstood |
| CLI: `--json`, no prompts | A tool it can drive without a person (CLI projects only) |

## 2. Confirm by running

The score is a static guess. Prove the important parts: run the setup and test commands from a clean clone (or `git stash -u` and a fresh dependency install) and note anything that needed a step nobody wrote down.

## 3. Fix in order of weight

Start with the top fixes the script lists. Typical changes:

- Write AGENTS.md with: setup, test, lint and type-check commands; where things live; the few rules a newcomer would break. Keep it under 100 lines and link to longer docs. If the `correct` skill has a rule table, include it.
- Add `test`, `lint` and `setup` entries to the manifest or Makefile, so each is one command.
- Add `.env.example` with every variable from the code. Dummy values only.
- For a CLI: add `--json` output, a `--yes`/`--no-input` flag, non-zero exit codes with clear messages, and `--help` text with an example per command.

Each fix gets its own commit. Rerun the score at the end and report before and after.

## Report

The score before and after, each fix with its commit, and anything that still needs a person (secrets, accounts, hardware).
