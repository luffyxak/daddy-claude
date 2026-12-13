# Working on daddy-claude

This repository is a toolkit of Agent Skills, subagents and hooks. Python is used only for the scripts, which must stay standard-library only and run on Python 3.10+.

## Commands

| Task | Command |
|---|---|
| Tests | `python -m pytest -q` |
| Lint | `ruff check .` |
| Format | `ruff format .` |
| Validate skills | `python skills/skill-forge/scripts/validate.py skills` |
| Slop check on your change | `python skills/luffy/scripts/slop.py --base main` |

CI runs all of these. Run them before calling a change done.

## Layout

- `skills/<name>/SKILL.md`: one skill per folder. Scripts in `scripts/`, long detail in `references/`, templates in `assets/`.
- `agents/`: subagent definitions used by the skills (`marathon`, `review`, `security`).
- `hooks/`: `hooks.json` plus the scripts it runs. Hooks must never crash a session: on bad input they exit 0.
- `tests/`: pytest. `tests/fixtures/` holds small sample projects for the Luffy profiler; they are data, not tests.
- `.claude-plugin/`: plugin and marketplace manifests. Bump the version in both together.

## Rules for changes

- Follow the `luffy` skill on this repo too: match the existing style, keep diffs small, no dead code, no narration comments.
- A new slop rule needs a firing test and a clean-code test in `tests/test_slop.py`, and must not fire on this repository (CI scans it).
- A new skill must pass `validate.py` with no warnings and be added to the table in `README.md` and to `skills/daddy/references/catalog.md` (a test checks the catalog). Add a router intent in `skills/daddy/scripts/route.py` if common requests should reach it.
- Write skill text in plain, direct language. Explain why a step matters instead of shouting rules.
