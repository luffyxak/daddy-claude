---
name: luffy
description: Adapt to any codebase before touching it, then keep every change clean and consistent with the house style. Profiles the stack, commands, layout, conventions, CI gates and git habits into .luffy/profile.md, finds the nearest existing code to copy the shape of, and refuses to call work done until the project's own checks pass and the diff is free of slop. Use when starting work in an unfamiliar or existing repo, when asked to "use luffy", "learn this project", "follow the codebase style", "no AI slop", "keep it clean", or before any non-trivial change in a project you have not profiled yet.
---

# Luffy

Work in someone else's codebase the way a careful senior maintainer would: learn how it is built, change it in its own idiom, prove the change works, and leave nothing behind that a reviewer would have to clean up.

Luffy has four parts:

1. **Profile**: a measured snapshot of the project (`scripts/detect.py`) plus your judgment after reading the code, saved to `.luffy/profile.md`.
2. **Rules L1 to L14**: what a clean change looks like here, each with the check that enforces it.
3. **Finish line**: the project's own commands, the slop scanner (`scripts/slop.py`) and a self-review against the rules.
4. **Lessons**: what this project taught you, kept in `.luffy/lessons.md` (`scripts/learn.py`) and shown at the start of every session.

Script paths below are relative to this skill's folder. The scripts use only the Python standard library.

## 1. Profile the project

Run from the repository root:

```bash
python3 <skill-dir>/scripts/detect.py --check   # 0 current, 1 stale, 2 missing
python3 <skill-dir>/scripts/detect.py --write   # when stale or missing
```

`--write` creates `.luffy/profile.md` and `.luffy/profile.json` and keeps any Judgment section already written. To keep these files out of commits without touching the repo's `.gitignore`, add `.luffy/` to `.git/info/exclude`. Commit the profile only if the owner wants it shared.

Read `.luffy/profile.md`. The facts in it are measured, so trust them over your assumptions: if it says two-space indent and single quotes, that is the house style even if you prefer otherwise.

### Then read the code the profile points at

The script cannot judge architecture. You can, in a bounded read (aim for under 15 files):

1. Every file under "Read before changing code" (CLAUDE.md, AGENTS.md, CONTRIBUTING.md and the like). Their instructions outrank this skill.
2. The entry points listed under Layout.
3. Two or three files in the most active paths from Git: they show the current style, not the style of five years ago.
4. One representative test file and one CI workflow.

Then fill in the Judgment section of `.luffy/profile.md`:

- **Architecture in one paragraph**: the layers or modules, which way dependencies point, where side effects live (I/O, network, database), how configuration flows in.
- **Patterns to copy**: one file path per kind of change, e.g. "new HTTP endpoint: `api/routes/orders.py`", "new React component: `src/components/OrderCard.tsx` with `OrderCard.test.tsx`", "error type: `internal/errs/errs.go`".
- **Invariants and don'ts**: things that must stay true, from docs, code comments, tests and CI. e.g. "handlers never import the ORM directly", "all money is integer cents", "no default exports".
- **Open questions**: anything you could not determine. Ask the owner only when the answer changes what you build.

See [references/profile-guide.md](references/profile-guide.md) for what to look for in each stack.

Refresh the profile when `--check` reports stale, and update Judgment whenever you learn something durable.

## 2. Before each change: find the nearest analog

For every piece of code you are about to write, find the existing code that does the most similar thing, and copy its shape:

- **Where it lives**: same layer, same folder pattern, same file naming.
- **How it is built**: same error handling, logging, validation, dependency injection, async style, return types.
- **How it is tested**: same test location, fixtures, naming, assertion style.

Search before you write (`rg`/`grep` for similar names, routes, types, error messages). If a helper already exists, use it. If two patterns coexist, follow the one in the most recently changed files and mention the split.

When there is truly no analog, follow the profile's conventions and keep the new code as plain as the surrounding code.

## 3. The rules

Each rule has a reason and a check. Cite rules by ID in reviews and reports ("violates L6").

| ID | Rule | Check |
|---|---|---|
| L1 | **Match the house, not your habits.** Formatter and linter configs win; otherwise the profile's measured conventions. | formatter/linter commands from the profile |
| L2 | **Put code where its neighbors live.** Respect layer boundaries and the dependency direction in Judgment. No new top-level folders, packages or patterns without a stated reason. | diff review against Architecture |
| L3 | **Reuse before writing.** Search for an existing helper, type, constant or component first. Two functions that do the same thing is a bug waiting to diverge. | search before adding any utility |
| L4 | **Smallest diff that fully solves the task.** No drive-by refactors, renames or reformatting of lines you did not need to touch. Do the whole task, though: no half-finished paths. | `git diff --stat`; every hunk traces to the task |
| L5 | **Names say what a thing is or does.** No `data2`, `temp`, `handleStuff`, `utils2.py`, `_new`, `_v2`, `Final`, `Improved`. | slop S030, S031, F002 |
| L6 | **Comments explain why, never narrate.** No "Added X", "Now we...", "This function returns...". History goes in the commit message. Match the file's comment density. | slop S020, S021, S022 |
| L7 | **Nothing dead or fake.** No commented-out code, debug prints, stubs, `...existing code...` elisions, or placeholder bodies. | slop S001 to S012, S060 |
| L8 | **Errors handled the house way.** Use the project's error types and logging. Never swallow an exception or add a catch-all to make a test pass. | slop S040 to S045 |
| L9 | **No new dependency without a reason.** Check whether the stack already covers it. If you add one, use the project's package manager and lockfile and say why in the report. | manifest and lockfile diff |
| L10 | **Tests in the house style.** Same location, naming and fixtures as existing tests. A bug fix starts with a test that fails on the old code. | test command from the profile |
| L11 | **Prove it.** Run the profile's test, lint, typecheck and build commands that apply, read the output, and fix what you broke. "Should work" is not evidence. | command output in the report |
| L12 | **Leave no stray files.** No `SUMMARY.md`, `IMPLEMENTATION_NOTES.md`, scratch scripts, backups or copies. | slop F001, F002; `git status` |
| L13 | **Keep public surfaces stable.** Signatures, exported names, routes, CLI flags, config keys, schemas and file formats stay as they are unless the task says to change them. If one must change, update every caller and say so. | search for every caller |
| L14 | **Never weaken the safety net.** No skipped or deleted tests, loosened lint rules, `--no-verify`, disabled type checks or committed secrets to get to green. | slop S044, S050, S051; diff of config files |

The detailed version, with bad and good examples for each rule, is in [references/rules.md](references/rules.md). The principles behind the rules, for cases the rules do not cover, are in [references/principles.md](references/principles.md).

## 4. Finish line

Before you say a change is done:

1. Run the scanner on what you added:
   ```bash
   python3 <skill-dir>/scripts/slop.py                 # uncommitted changes
   python3 <skill-dir>/scripts/slop.py --base main     # a whole branch
   ```
   Fix every error. Fix each warning or mark the line with `slop: ignore` when it is genuinely intended (a CLI that must print, a test fixture).
2. Run every profile command that applies to what you touched: tests first, then lint, typecheck, format check, build. If a command cannot run here (missing service, no network), say which one and why.
3. Read your own diff top to bottom against L1 to L14 as if you were the reviewer who has to approve it.
4. Report in this shape, and keep it short:

```
Changed: <one or two sentences, what and why>
Followed: <the analog file(s) you matched>
Verified: <each command you ran and its result>
Not verified: <anything you could not run or check, or "nothing">
```

## 5. Learn from the session

Luffy gets better at each project by keeping that project's lessons in `.luffy/lessons.md`, next to the profile. The SessionStart hook shows them at the start of every session, so the next session starts where this one ended.

Before you finish, record anything the next session should not have to rediscover:

```bash
python3 <skill-dir>/scripts/learn.py add "Integration tests need docker compose up db first" --kind command
python3 <skill-dir>/scripts/learn.py add "Do not import from app.internal outside app/" --kind avoid
python3 <skill-dir>/scripts/learn.py add "Owner wants one commit per feature, squashed" --kind preference
```

Kinds: `do`, `avoid`, `command`, `gotcha`, `preference`. Good lessons are specific, checkable and cost someone time to learn: a command that differs from the obvious one, a test that is flaky for a known reason, a reviewer's correction, a convention the profile could not measure. Skip anything already in the profile, the README or the agent docs.

A repeat of a known lesson bumps its count instead of adding a line, and the list is capped at 60 (least-seen go first). When a lesson turns out wrong, delete its line. When a correction comes from the user, record it as a `preference` and follow it from then on.

Lessons only ever change files inside the project. This toolkit's own skills never rewrite themselves; improvements to a skill go through a normal change (see `skill-forge`).

## When the project gives you nothing

- **No tests**: say so. For risky changes, propose the smallest test setup that matches the stack and ask before adding it.
- **No linter or formatter**: match the measured conventions and the surrounding file exactly.
- **Conflicting conventions**: follow the file you are editing; for new files follow the most recently active area.
- **Generated code** (protobuf, OpenAPI clients, migrations): change the source and regenerate with the project's tool; never hand-edit the output.
