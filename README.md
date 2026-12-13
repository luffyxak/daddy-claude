<p align="center">
  <img src="assets/icon.png" alt="Daddy Claude" width="128" height="128">
</p>

<h1 align="center">Daddy Claude</h1>

<p align="center">
  Skills, subagents and hooks that make coding agents learn your codebase first and leave it cleaner than they found it.
</p>

<p align="center">
  <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-blue.svg"></a>
  <img alt="15 skills" src="https://img.shields.io/badge/skills-15-orange.svg">
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-informational.svg">
  <img alt="No dependencies" src="https://img.shields.io/badge/dependencies-none-success.svg">
</p>

---

Coding agents are fast, and they are bad at two things: fitting into a codebase they have never seen, and knowing when they are actually done. The result is familiar. Code in a style nobody on the team uses, a new helper that duplicates an old one, `# Added error handling` comments, an `except: pass` that makes the test go green, and a cheerful "all done" with nothing run.

Daddy Claude is a toolkit that goes after those failures directly:

- **Luffy**, the flagship skill, profiles any repository (stack, commands, layout, measured conventions, CI gates, git habits), writes it down, and holds every change to 14 rules backed by a scanner that catches 30 kinds of slop.
- **14 more skills** for the rest of the job: planning, long multi-session builds, verifying, debugging, reviewing, security, TDD, refactoring, docs, shipping, handoffs, UI critique and writing new skills.
- **5 subagents** that give the skills a second opinion: a planner, a skeptical evaluator, a reviewer, a security auditor and a critic that tries to disprove findings.
- **4 hooks** that run without being asked: block destructive shell commands, flag slop the moment it is written, load project context at session start, and save git state before the context is compacted.

Everything is plain Markdown and standard-library Python. Nothing to install beyond copying files, and nothing phones home.

## Contents

- [Quick start](#quick-start)
- [Luffy](#luffy)
- [The skills](#the-skills)
- [The harness: agents and hooks](#the-harness-agents-and-hooks)
- [Long builds with marathon](#long-builds-with-marathon)
- [Configuration](#configuration)
- [Repository layout](#repository-layout)
- [Development](#development)
- [Credits and license](#credits-and-license)

## Quick start

### Claude Code plugin (skills, agents and hooks)

```text
/plugin marketplace add luffyxak/daddy-claude
/plugin install daddy-claude@daddy-claude
```

Restart Claude Code, then try:

```text
Use luffy to learn this project, then add a /health endpoint.
```

### Skills only, for any agent that reads Agent Skills

The skills use the open Agent Skills layout (a folder with a `SKILL.md`), so they also work in other tools that read that format.

```bash
git clone https://github.com/luffyxak/daddy-claude
cd daddy-claude
scripts/install.sh                 # ~/.claude/skills (all projects)
scripts/install.sh --project       # ./.claude/skills (current project only)
scripts/install.sh --agents        # ~/.agents/skills (shared location some tools read)
scripts/install.sh --only luffy,verify,review
```

Python 3.10 or newer is needed for the scripts. The skills themselves are just text.

## Luffy

Luffy makes an agent work like a careful maintainer who just joined the team: learn how the project is built, change it in its own idiom, prove the change works, and leave nothing for a reviewer to clean up. It works on any language or architecture because it measures the project instead of assuming one.

### 1. Profile

`detect.py` reads the repository and writes `.luffy/profile.md`. It recognizes package managers and frameworks across JavaScript/TypeScript, Python, Go, Rust, Ruby, PHP, Java/Kotlin, .NET, Dart/Flutter, Elixir and Swift, then measures what the code actually does. A real excerpt:

```markdown
## Commands
| Kind | Command | From |
|---|---|---|
| build | `pnpm build` | package.json scripts |
| test | `pnpm test` | package.json scripts |
| lint | `pnpm lint` | package.json scripts |
| typecheck | `pnpm typecheck` | package.json scripts |

## Layout
- Top-level: `src/` (2), `test/` (1)
- Entry points: `src/index.ts`
- Tests: 1 file, named <name>.test.ts, kept in a separate test directory

## Conventions
- TypeScript: indent 2 spaces, files in lowercase, lines ≤ ~44 chars (p95)
```

It also pulls the exact commands CI runs, the conventional-commit habit and the most active paths from git history, and any `CLAUDE.md`, `AGENTS.md` or `CONTRIBUTING.md` that the agent must read first.

Then the agent reads a handful of the files the profile points at and fills in the part a script cannot: the architecture in a paragraph, which files to copy the shape of, the invariants not to break and the open questions. Re-running the profiler keeps that section. A fingerprint of the manifests and CI files tells the agent (and the session-start hook) when the profile has gone stale.

### 2. Copy the nearest analog

Before writing anything, the agent finds the existing code that most resembles the change (the sibling endpoint, the similar component, the related test) and copies its placement, error handling, logging and test style.

### 3. Follow the rules

| ID | Rule |
|---|---|
| L1 | Match the house, not your habits |
| L2 | Put code where its neighbors live |
| L3 | Reuse before writing |
| L4 | Smallest diff that fully solves the task |
| L5 | Names say what a thing is or does |
| L6 | Comments explain why, never narrate |
| L7 | Nothing dead or fake |
| L8 | Errors handled the house way |
| L9 | No new dependency without a reason |
| L10 | Tests in the house style |
| L11 | Prove it |
| L12 | Leave no stray files |
| L13 | Keep public surfaces stable |
| L14 | Never weaken the safety net |

Each rule has a reason and a check. The long form, with bad and good examples, is in [skills/luffy/references/rules.md](skills/luffy/references/rules.md).

### 4. Cross the finish line

`slop.py` scans only the lines a change adds, so old code does not drown the signal:

```bash
python3 skills/luffy/scripts/slop.py              # since HEAD, plus untracked files
python3 skills/luffy/scripts/slop.py --base main  # a whole branch
python3 skills/luffy/scripts/slop.py src/app.py   # whole files
```

```text
src/orders.py:41  ERROR  S040  error swallowed: the handler does nothing
    except ValueError:
src/orders.py:12  WARN   S020  comment narrates the edit instead of explaining the code; history belongs in the commit message
    # Added validation for refunds
```

What it catches:

| Group | Examples |
|---|---|
| Left-behind debugging | `debugger`, `breakpoint()`, `binding.pry`, `console.log`, `dbg!`, `var_dump` |
| Fake or elided work | `// ...existing code...`, `NotImplementedError` stubs, "your code here" bodies |
| Comment slop | narration ("Added X", "Now we..."), restating the code, marketing words, emoji, ownerless TODOs, commented-out code |
| Names | `handle_stuff`, `data2`, `parse_v2`, `UserServiceFinal` |
| Error handling and types | empty `catch`, `except: pass` (one or two lines), bare `except`, TypeScript `any`, suppressions with no reason, discarded Go errors |
| Secrets | private keys, AWS, GitHub, Slack, Stripe, Google and common API key shapes |
| Prose | marketing words, stock AI phrasing, "100x faster" claims with nothing behind them | <!-- slop: ignore -->
| Files | `SUMMARY.md`-style report files, `_backup` and `_copy` files |

Silence a line that is intended with a trailing `slop: ignore` comment. With the plugin installed, the same scanner runs as a hook after every edit and hands its findings straight back to the agent.

The agent then runs the project's own test, lint, typecheck and build commands and reports what changed, which rules it followed, what it verified and what it could not.

## The skills

| Skill | Use it to |
|---|---|
| [luffy](skills/luffy/SKILL.md) | Learn any codebase and keep every change clean and in its style |
| [plan](skills/plan/SKILL.md) | Turn a short request into a spec and a build plan with checkable steps |
| [marathon](skills/marathon/SKILL.md) | Run a long build to completion with a planner, a builder and an independent evaluator |
| [verify](skills/verify/SKILL.md) | Prove a change works with the project's real commands before saying "done" |
| [debug](skills/debug/SKILL.md) | Find the actual cause of a bug through reproduction and evidence, then fix it with a regression test |
| [review](skills/review/SKILL.md) | Review a diff or PR for real defects, ranked by severity with confidence |
| [security](skills/security/SKILL.md) | Threat-model, hunt, verify and patch vulnerabilities in code you are authorized to assess |
| [tdd](skills/tdd/SKILL.md) | Build or fix behavior test-first and write tests worth keeping |
| [refactor](skills/refactor/SKILL.md) | Restructure code in small verified steps without changing behavior |
| [deslop](skills/deslop/SKILL.md) | Strip machine-written tells from code and prose without changing meaning |
| [git-ship](skills/git-ship/SKILL.md) | Split work into clean commits and write PR descriptions reviewers can act on |
| [handoff](skills/handoff/SKILL.md) | Save state so a fresh session or a teammate can pick up the work |
| [ui-critic](skills/ui-critic/SKILL.md) | Grade a UI in a real browser on design, originality, craft and function, then iterate |
| [docs](skills/docs/SKILL.md) | Write READMEs, references, architecture notes and ADRs grounded in the code |
| [skill-forge](skills/skill-forge/SKILL.md) | Create, test and validate new skills |

Skills load only when their description matches the task, so having all fifteen installed costs a few lines of context until one is needed. You can also call one by name: "use the security skill on the payments service".

## The harness: agents and hooks

### Subagents

| Agent | Role |
|---|---|
| [planner](agents/planner.md) | Writes the spec and build plan; ambitious on outcomes, conservative on technical detail |
| [evaluator](agents/evaluator.md) | Exercises the running software and grades it against the agreed contract with hard pass marks |
| [reviewer](agents/reviewer.md) | Reviews a diff in context and ranks findings by severity |
| [security-auditor](agents/security-auditor.md) | Verifies one suspected vulnerability at a time and rates it from its preconditions |
| [critic](agents/critic.md) | Tries to disprove another agent's findings and drops the ones that do not hold |

The pattern behind them: the agent that builds something is the wrong one to judge it. Splitting the judge into its own context, with a skeptical brief and concrete criteria, catches what self-review waves through.

### Hooks

| Event | Script | What it does |
|---|---|---|
| Before a shell command | `hooks/guard_bash.py` | Blocks a short list of commands that are destructive and almost never intended: `rm -rf` on `/`, `~` or `.`, force-push without a lease, `curl ... \| sh`, writes to disk devices, `chmod -R 777 /`, fork bombs |
| After Edit or Write | `skills/luffy/scripts/slop.py --hook` | Scans the text just written and returns findings to the agent so it fixes them right away |
| Session start | `hooks/session_start.py` | Mentions the Luffy profile (and whether it is stale) and any handoff note left in the project |
| Before compaction | `hooks/pre_compact.py` | Saves branch, uncommitted changes and recent commits to `.daddy/handoff-auto.md` |

All hooks exit cleanly on unexpected input, so they cannot wedge a session.

## Long builds with marathon

For work that outlasts one context window, the `marathon` skill runs a loop that keeps quality from drifting:

```text
plan ──► contract ──► build ──► evaluate ──┬─► pass ──► next step
          ▲                                │
          └──────────── fix ◄── fail ◄─────┘   (3 failed rounds: stop and report a blocker)
```

- The **planner** writes the spec and an ordered plan in `.marathon/`.
- Before each step, builder and evaluator agree a **contract**: exactly what will be built and how it will be checked.
- The **builder** works one step at a time and commits.
- The **evaluator** runs the software, grades against the contract and writes a review. Any failed must-have fails the step.
- Progress, reviews and a handoff note live in files, so a context reset or a new session continues instead of starting over.

## Configuration

| Variable | Values | Effect |
|---|---|---|
| `DADDY_SLOP` | `warn` (default), `strict`, `off` | Slop hook level. `strict` adds info-level findings; `off` disables the hook |
| `DADDY_GUARD` | unset, `off` | `off` disables the shell command guard |

Files the skills create inside your project (`.luffy/`, `.daddy/`, `.marathon/`, `SECURITY-REVIEW/`) are working files. The skills have the agent list them in `.git/info/exclude`, and the pre-compact hook does it for `.daddy/`, so they stay out of commits unless you choose to share them.

## Repository layout

```text
daddy-claude/
├── .claude-plugin/     plugin.json and marketplace.json
├── agents/             planner, evaluator, reviewer, security-auditor, critic
├── assets/             icon
├── hooks/              hooks.json and the hook scripts
├── scripts/install.sh  copy skills into any skills directory
├── skills/             15 skills, each a folder with SKILL.md
│   ├── luffy/
│   │   ├── SKILL.md
│   │   ├── references/ rules.md, profile-guide.md
│   │   └── scripts/    detect.py, slop.py
│   └── ...
└── tests/              pytest suite and sample projects
```

## Development

```bash
pip install pytest ruff
python -m pytest -q                                   # 77 tests
ruff check . && ruff format --check .
python skills/skill-forge/scripts/validate.py skills  # every skill passes with no warnings
```

CI runs these on Python 3.10, 3.12 and 3.13 on Linux and on macOS, and scans the toolkit with its own slop scanner. See [CONTRIBUTING.md](CONTRIBUTING.md) to add a skill or a rule.

## Credits and license

Every file here was written for this project. The design learned from public work by others, credited in [CREDITS.md](CREDITS.md).

Daddy Claude is an independent community project. It is not affiliated with or endorsed by Anthropic.

Released under the [MIT License](LICENSE).
