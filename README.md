<p align="center">
  <img src="assets/hero.webp" alt="Title animation: a straw-hat figure sits under a glowing sun, powers up, and the words Daddy Claude light up in fire" width="100%">
</p>

<p align="center">
  <img src="assets/tagline.svg" alt="Learns any codebase and picks the right skills. Tests it, secures it, and gets it ready to ship." width="100%">
</p>

<p align="center">
  <a href="https://github.com/luffyxak/daddy-claude/actions/workflows/ci.yml"><img alt="CI" src="https://img.shields.io/github/actions/workflow/status/luffyxak/daddy-claude/ci.yml?branch=main&label=CI&color=8b7cf6&labelColor=12103a&style=for-the-badge"></a>
  <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-8b7cf6?labelColor=12103a&style=for-the-badge"></a>
  <img alt="37 skills" src="https://img.shields.io/badge/skills-37-ff7a1a?labelColor=12103a&style=for-the-badge">
  <img alt="5 agents" src="https://img.shields.io/badge/agents-5-ff7a1a?labelColor=12103a&style=for-the-badge">
  <img alt="5 hooks" src="https://img.shields.io/badge/hooks-5-ff7a1a?labelColor=12103a&style=for-the-badge">
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-fbbf24?labelColor=12103a&style=for-the-badge">
  <img alt="No dependencies" src="https://img.shields.io/badge/dependencies-none-fbbf24?labelColor=12103a&style=for-the-badge">
</p>

<p align="center">
  <a href="#quick-start"><b>Quick start</b></a> ·
  <a href="docs/GUIDE.md"><b>Guide</b></a> ·
  <a href="#what-you-can-ask"><b>What you can ask</b></a> ·
  <a href="#the-gears"><b>The gears</b></a> ·
  <a href="#luffy"><b>Luffy</b></a> ·
  <a href="#test-security-and-launch-plans-for-your-project"><b>Test, security, launch</b></a> ·
  <a href="#every-skill"><b>Every skill</b></a>
</p>

<img src="assets/divider.svg" alt="" width="100%">

Daddy Claude is one plugin for the whole coding job. Ask for anything, from "fix this bug" to "build me the app", and it works out what kind of work it is, how much rigor it deserves and which skills to run in which order. It learns each project before touching it, plans and runs the tests that project actually needs, checks its security, gets it ready to deploy, and keeps notes so it is better at your project the next time.

<p align="center">
  <img src="assets/demo.svg" alt="A session where Daddy Claude checks whether a sample Express and Prisma API is ready for production, fixes the gaps and reports it ready" width="900">
  <br>
  <sub>An abridged session on a sample Express + Prisma API. The chain, test layers, scanner list and scorecards are the toolkit's real output for that project.</sub>
</p>

<img src="assets/divider.svg" alt="" width="100%">

## Why it exists

Coding agents are fast and still fail in familiar ways. They write in a style nobody on the team uses, add a helper that duplicates an old one, leave `# Added error handling` comments, make a test pass with `except: pass`, skip the tests that matter, and announce "all done" with nothing run. Daddy Claude goes after each of those directly:

- **It asks before it builds.** For a new or vague project, `grill-me` asks the questions that change the result, one at a time with a default for each, and saves the answers as a brief every later step reads.
- **It picks the work for you.** The `daddy` router maps any request to a chain of skills and a gear. If nothing installed fits, it searches for a well-maintained outside skill, MCP server or library, vets it, and proposes it. Nothing outside is installed without your yes.
- **It fits into your codebase.** `luffy` measures the project (stack, commands, layout, conventions, CI gates) and holds every change to 14 rules backed by a 30-rule slop scanner.
- **It tests what your project needs.** `test-plan` decides which test layers apply to this project, writes the plan, builds the missing tests and runs them.
- **It checks security and deploy readiness.** `security` runs the scanners that fit your lockfiles and then a threat-modelled manual review. `launch` scores readiness from evidence and closes the gaps.
- **It proves its claims.** `verify` ends with a verdict, `blast-radius` finds and proves the one fact a change's safety rests on, and `challenge` keeps only review findings that come with proof.
- **It gets better at your project.** Lessons from each session are saved in the project and shown at the start of the next one. `reflect` turns a session's corrections into lessons, and `correct` turns a mistake that keeps coming back into a check that fails.
- **It explains itself.** Say "help" for every skill with example prompts, or "help: what does gear-4th do" for one.

Everything is plain Markdown and standard-library Python. Nothing to install beyond copying files, and nothing phones home.

<img src="assets/divider.svg" alt="" width="100%">

## Quick start

### Claude Code plugin (skills, agents and hooks)

```text
/plugin marketplace add luffyxak/daddy-claude
/plugin install daddy-claude@daddy-claude
```

Restart Claude Code, then just ask:

```text
daddy, is this project ready for production?
```

### Skills only, for any agent that reads Agent Skills

The skills use the open Agent Skills layout (a folder with a `SKILL.md`), so other tools that read that format can use them too.

```bash
git clone https://github.com/luffyxak/daddy-claude
cd daddy-claude
scripts/install.sh                 # ~/.claude/skills (all projects)
scripts/install.sh --project       # ./.claude/skills (current project only)
scripts/install.sh --agents        # ~/.agents/skills (shared location some tools read)
scripts/install.sh --only daddy,luffy,test-plan,security,launch
```

Python 3.10 or newer runs the scripts. `test-plan` reads the project through `luffy`, so install them together.

<img src="assets/divider.svg" alt="" width="100%">

## What you can ask

| You say | What runs |
|---|---|
| "Fix the login bug where users get logged out" | luffy → debug → verify → git-ship |
| "Add CSV export to the reports page" | luffy → plan → tdd → verify → review → git-ship |
| "Plan all the tests this project needs and run them" | luffy → test-plan |
| "Is this ready for production?" | luffy → test-plan → security → launch |
| "Checkout is slow" | luffy → perf → verify |
| "Run this in Gear 4th" | gear-4th (a multi-session build loop) |
| "Build me an invoicing app" | gear-5th (idea to a deploy-ready release candidate) |
| "Is there an MCP server for Linear?" | daddy: search, vet, propose, install on your yes |
| "Grill me about my app idea first" | grill-me → plan |
| "CI is red on my PR" | ci-fix → verify |
| "Is it safe to merge this?" | blast-radius → challenge |
| "Keep going until the tests pass" | loop (repeats with a cap and a done check) |
| "How does auth work here?" | explain |
| "What did I get done this week?" | recall |
| "Unslop the README" | unslop |
| "help" | help: every skill, grouped, with example prompts |

You can also name any skill directly: "use the security skill on the payments service". New to the toolkit? The [guide](docs/GUIDE.md) walks through a first session.

<img src="assets/divider.svg" alt="" width="100%">

## How it works

```mermaid
%%{init: {'theme':'base','themeVariables':{'primaryColor':'#16124a','primaryTextColor':'#fff7e6','primaryBorderColor':'#8b7cf6','lineColor':'#ff7a1a','secondaryColor':'#2a1f6b','tertiaryColor':'#0d0b24','fontFamily':'-apple-system, Segoe UI, Helvetica, Arial, sans-serif'}}}%%
flowchart LR
    ask([Your request]) --> daddy{daddy router}
    daddy -.->|vague| grill[grill-me: brief]
    grill -.-> daddy
    daddy -->|picks| gear[Gear 2nd to 5th]
    daddy -->|routes| chain[Skill chain]
    daddy -.->|nothing fits| outside[Find and vet outside tools]
    outside -.->|your yes| chain
    gear --> chain
    chain --> luffy[luffy: profile and rules]
    luffy --> work[plan · tdd · debug · refactor · perf]
    work --> checks[test-plan · security · review]
    checks --> launch[launch: deploy-ready]
    agents[[planner · evaluator · reviewer · security-auditor · critic]] -. independent checks .-> checks
    launch --> lessons[(.luffy/lessons.md)]
    lessons -. next session .-> luffy
```

Hooks run underneath all of it: a guard blocks destructive shell commands, the slop scanner checks every edit, the session-start hook loads the project profile, brief and lessons, a pre-compact hook saves state before the context is trimmed, and during a `loop` a stop hook keeps the work going until its finish line.

<img src="assets/divider.svg" alt="" width="100%">

## The gears

Gears set how much planning, testing and independent checking a piece of work gets. Each gear keeps everything from the one below and adds specific steps, listed here, so you can see exactly what you get for the extra time. `daddy` picks a gear from the risk and size of the work, and you can always name one.

<p align="center">
  <img src="assets/gears.svg" alt="Gear 2nd, focused. Gear 3rd, reviewed. Gear 4th, marathon. Gear 5th, release. Each gear keeps everything from the one below." width="100%">
</p>

| | Gear 2nd | Gear 3rd | Gear 4th | Gear 5th |
|---|---|---|---|---|
| **Best for** | one change in one module | cross-module work, auth, payments, data | a feature too big for one session | an app or major release, idea to deploy-ready |
| Project profile, nearest analog, rules L1 to L14 | ✓ | ✓ | ✓ | ✓ |
| Failing test first, full verify ladder, slop scan | ✓ | ✓ | ✓ | ✓ |
| Written plan with runnable acceptance checks | | ✓ | ✓ | ✓ |
| Test plan for the touched area | | ✓ | whole feature, incl. e2e | whole project, every layer |
| Security | | scan + changed surface | full review of the feature | full threat-modelled review |
| Independent reviewer and critic agents | | ✓ | ✓ | ✓ |
| Blast radius: the change's one safety fact, proven | | ✓ | ✓ | ✓ |
| Clean commits and PR description | | ✓ | ✓ | ✓ |
| Milestone contracts, evaluator runs the app | | | ✓ | ✓ |
| Performance budget | | | ✓ | targets on main journeys |
| Launch readiness scorecard | | | ✓ | gaps closed, release checklist, rollback |
| Survives context resets (handoff notes, decision log) | | | ✓ | ✓ |
| Proof-only adversarial review per milestone | | | ✓ | ✓ |
| Discovery with grill-me, spec sign-off, decision records, docs | | | | ✓ |
| Arena: three attempts at the hardest-to-undo choice | | | | ✓ |
| Red team: three agents try to break the release | | | | ✓ |
| Stops for you at | nothing extra | risky plans | spec, scope changes, anything external | assumptions, spec and stack, before deploy |

No gear deploys, publishes or spends money on its own. Gear 5th is the most thorough, and its final report still lists what was not tested and why.

<img src="assets/divider.svg" alt="" width="100%">

## Luffy

Luffy makes an agent work like a careful maintainer who just joined the team: learn how the project is built, change it in its own idiom, prove the change works, and leave nothing for a reviewer to clean up. It works on any language or architecture because it measures the project instead of assuming one.

#### 1. Profile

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

#### 2. Copy the nearest analog

Before writing anything, the agent finds the existing code that most resembles the change (the sibling endpoint, the similar component, the related test) and copies its placement, error handling, logging and test style.

#### 3. Follow the rules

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

#### 4. Cross the finish line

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
| Prose | marketing words, stock AI phrasing, "100x faster" claims with nothing behind them (the `unslop` skill goes further for docs) | <!-- slop: ignore -->
| Files | `SUMMARY.md`-style report files, `_backup` and `_copy` files |

Silence a line that is intended with a trailing `slop: ignore` comment. With the plugin installed, the same scanner runs as a hook after every edit and hands its findings straight back to the agent.

The agent then runs the project's own test, lint, typecheck and build commands and reports what changed, which rules it followed, what it verified and what it could not.

#### 5. Learn from the session

Each project keeps its own lessons in `.luffy/lessons.md`: commands that differ from the obvious ones, flaky tests and why, corrections from reviewers, the owner's preferences.

```bash
python3 skills/luffy/scripts/learn.py add "Integration tests need docker compose up db first" --kind command
python3 skills/luffy/scripts/learn.py add "Owner wants one commit per feature" --kind preference
```

Repeats bump a count instead of adding a line, the list is capped at 60, and the session-start hook shows the most-confirmed ones every time a session opens. The same hook refreshes a stale profile when manifests or CI change (`DADDY_AUTOREFRESH=off` to disable). Lessons only change files inside your project; the toolkit's own skills never rewrite themselves.

<img src="assets/divider.svg" alt="" width="100%">

## Test, security and launch plans for your project

These three skills are built to be specific to the project in front of them, not generic checklists.

### test-plan

```bash
python3 skills/test-plan/scripts/plan_tests.py .          # preview
python3 skills/test-plan/scripts/plan_tests.py . --write  # docs/testing/test-plan.md
```

It reads what the project is (web UI, API, CLI, mobile, background jobs, data or ML, LLM features, library) and lists the layers that apply, each with a priority, the reason and a tool, preferring tools the project already has. A CLI gets golden output tests and no browser tests; an API gets authorization tables, contract and load tests; a web app gets end-to-end journeys, accessibility and visual checks. The agent then ranks scenarios by risk, builds the missing tests in the house style, runs every layer and records the results, including what could not run here.

### security

```bash
python3 skills/security/scripts/checks.py .        # which checks fit, which tools are installed
python3 skills/security/scripts/checks.py . --run  # run them, plus a built-in committed-secret scan
```

The baseline is chosen from the files present: `npm`/`pnpm`/`yarn audit`, `pip-audit`, `govulncheck`, `cargo audit`, `bundler-audit` and `composer audit` per lockfile, gitleaks for secrets, Semgrep plus the language's own analyzer, and Trivy, Hadolint and zizmor for containers, Terraform and GitHub Actions. Missing tools are listed with their install command and installed only on your yes. Then the manual review: threat model, hunt by focus area, verify each candidate separately, rate severity from preconditions, patch with a regression test and search for variants.

### launch

```bash
python3 skills/launch/scripts/ready.py .
```

```text
**Not ready**: 2 pass, 11 warn, 1 fail
| config     | No .env committed          | FAIL | committed: .env; rotate any real values in it |
| deploy     | Base image pinned          | WARN | pin a version instead of node:latest          |
| deploy     | Container runs as non-root | WARN | no USER line; the app runs as root            |
| operations | Health check               | WARN | a server with no /health or /ready route      |
```

It checks secrets and config, lockfiles and runtime pins, the container (pinned base, non-root user, `.dockerignore`), health checks, migrations, CI, tests and README. The skill then closes the gaps in the project's style, adds a deploy setup if there is none ([patterns per stack](skills/launch/references/deploy.md)), and writes `docs/release.md` with verification and rollback steps. Deploying waits for your yes.

<img src="assets/divider.svg" alt="" width="100%">

## Finding what is not installed

When a request needs something this toolkit does not have, `daddy` looks in order: what is already in the session and the project, the official package for the service, then skill collections, MCP registries, package registries and GitHub. Every outside candidate is vetted before it is proposed:

```bash
python3 skills/daddy/scripts/vet_repo.py owner/repo
```

The score weighs recent activity, adoption, license and maintenance, and lists blockers such as an archived repo or no license. The agent also reads what the code runs and can access. You get one to three options with the trade-offs, and nothing is installed or run until you say yes.

<img src="assets/divider.svg" alt="" width="100%">

## Every skill

**Start here**

| Skill | Use it to |
|---|---|
| [daddy](skills/daddy/SKILL.md) | Route any request to the right skills and gear, and find and vet outside tools |
| [help](skills/help/SKILL.md) | Explain every skill, agent and hook, with example prompts |
| [grill-me](skills/grill-me/SKILL.md) | Ask the questions that decide a project, one at a time, and save a brief |
| [luffy](skills/luffy/SKILL.md) | Learn any codebase, keep every change clean and in its style, and keep per-project lessons |

**Gears**

| Skill | Use it to |
|---|---|
| [gear-2nd](skills/gear-2nd/SKILL.md) | Do one focused change, test-first, verified and slop-free |
| [gear-3rd](skills/gear-3rd/SKILL.md) | Plan, build, security-check, blast-radius and independently review a cross-module change |
| [gear-4th](skills/gear-4th/SKILL.md) | Run a multi-session build with contracts, a decision log and an evaluator that uses the running app |
| [gear-5th](skills/gear-5th/SKILL.md) | Take a product from idea to a deploy-ready release candidate with a red-team pass |

**Plan and build**

| Skill | Use it to |
|---|---|
| [plan](skills/plan/SKILL.md) | Turn a short request into a spec and a build plan with checkable steps |
| [sharpen](skills/sharpen/SKILL.md) | Rewrite a request into the deeper version an expert would ask for |
| [tdd](skills/tdd/SKILL.md) | Build or fix behavior test-first and write tests worth keeping |
| [marathon](skills/marathon/SKILL.md) | Run a long build with a planner, a builder, an independent evaluator and a decision log |
| [loop](skills/loop/SKILL.md) | Repeat a task across turns until a done check passes, with a hard cap |
| [arena](skills/arena/SKILL.md) | Get several independent attempts, grade them on a rubric, keep the best |

**Understand**

| Skill | Use it to |
|---|---|
| [explain](skills/explain/SKILL.md) | Explain how code works, why it is built that way, or teach it plainly |
| [recall](skills/recall/SKILL.md) | Recap recent work from git, find where work left off, find past decisions |

**Check and fix**

| Skill | Use it to |
|---|---|
| [verify](skills/verify/SKILL.md) | Prove a change works with real commands and a baseline, and end with a verdict |
| [debug](skills/debug/SKILL.md) | Find the actual cause of a bug through reproduction and evidence, then fix it with a regression test |
| [review](skills/review/SKILL.md) | Review a diff or PR for real defects, ranked by severity with confidence |
| [challenge](skills/challenge/SKILL.md) | Send three adversarial reviewers at a change and keep only what they prove |
| [blast-radius](skills/blast-radius/SKILL.md) | Find what a change can break and prove the fact its safety rests on |
| [security](skills/security/SKILL.md) | Run the scanners that fit, then threat-model, hunt, verify and patch |
| [perf](skills/perf/SKILL.md) | Set a target, benchmark, profile and keep only the changes the numbers support |
| [test-plan](skills/test-plan/SKILL.md) | Decide every test layer a project needs, build the missing tests and run the plan |
| [ci-fix](skills/ci-fix/SKILL.md) | Read the real CI failure and fix one cause at a time until every check passes |

**Ship**

| Skill | Use it to |
|---|---|
| [git-ship](skills/git-ship/SKILL.md) | Split work into clean commits and write PR descriptions reviewers can act on |
| [launch](skills/launch/SKILL.md) | Score deploy readiness, close the gaps, and write a release checklist with rollback |
| [handoff](skills/handoff/SKILL.md) | Save state so a fresh session or a teammate can pick up the work |

**Clean code and writing**

| Skill | Use it to |
|---|---|
| [refactor](skills/refactor/SKILL.md) | Restructure code in small verified steps without changing behavior |
| [deslop](skills/deslop/SKILL.md) | Strip machine-written tells from code and comments without changing behavior |
| [unslop](skills/unslop/SKILL.md) | Scan and fix AI-sounding prose in docs, READMEs and messages |
| [docs](skills/docs/SKILL.md) | Write READMEs, references, architecture notes and ADRs grounded in the code |
| [ui-critic](skills/ui-critic/SKILL.md) | Grade a UI in a real browser on design, originality, craft and function, then iterate |

**Learn and improve**

| Skill | Use it to |
|---|---|
| [reflect](skills/reflect/SKILL.md) | Turn a session's corrections and discoveries into lessons and proposed edits |
| [correct](skills/correct/SKILL.md) | Make a repeated mistake impossible with structure, types or a check |
| [agent-ready](skills/agent-ready/SKILL.md) | Score and fix how well an agent can work in a repo |
| [skill-forge](skills/skill-forge/SKILL.md) | Create, test and validate new skills |

Skills load only when their description matches the task, so having all of them installed costs a few lines of context until one is needed. The full map, with agents, hooks and common chains, is in the [catalog](skills/daddy/references/catalog.md).

<img src="assets/divider.svg" alt="" width="100%">

## Agents and hooks

### Subagents

| Agent | Role |
|---|---|
| [planner](agents/planner.md) | Writes the spec and build plan; ambitious on outcomes, conservative on technical detail |
| [evaluator](agents/evaluator.md) | Exercises the running software and grades it against the agreed contract with hard pass marks |
| [reviewer](agents/reviewer.md) | Reviews a diff in context and ranks findings by severity |
| [security-auditor](agents/security-auditor.md) | Verifies one suspected vulnerability at a time and rates it from its preconditions |
| [critic](agents/critic.md) | Tries to disprove another agent's findings and drops the ones that do not hold |

The agent that builds something is the wrong one to judge it. Each judge works in its own context with a skeptical brief and concrete criteria, which catches what self-review waves through.

### Hooks

| Event | Script | What it does |
|---|---|---|
| Before a shell command | `hooks/guard_bash.py` | Blocks commands that are destructive and almost never intended: `rm -rf` on `/`, `~` or `.`, force-push without a lease, `curl ... \| sh`, writes to disk devices, `chmod -R 777 /`, fork bombs |
| After Edit or Write | `skills/luffy/scripts/slop.py --hook` | Scans the text just written and returns findings so the agent fixes them right away |
| Session start | `hooks/session_start.py` | Loads the Luffy profile (refreshing it when stale), the grill-me brief, the project's top lessons, an active loop and any handoff note |
| Before compaction | `hooks/pre_compact.py` | Saves branch, uncommitted changes and recent commits to `.daddy/handoff-auto.md` |
| When the agent stops | `hooks/loop.py` | Only during a `loop`: feeds the prompt back until the done promise appears or the iteration cap is reached |

All hooks exit cleanly on unexpected input, so they cannot wedge a session.

<img src="assets/divider.svg" alt="" width="100%">

## Configuration

| Variable | Values | Effect |
|---|---|---|
| `DADDY_SLOP` | `warn` (default), `strict`, `off` | Slop hook level. `strict` adds info-level findings; `off` disables the hook |
| `DADDY_GUARD` | unset, `off` | `off` disables the shell command guard |
| `DADDY_AUTOREFRESH` | unset, `off` | `off` stops the session-start hook from refreshing a stale profile |
| `DADDY_LOOP` | unset, `off` | `off` disables the loop stop hook |

Working files the skills create in your project (`.luffy/`, `.daddy/`, `.marathon/`, `SECURITY-REVIEW/`) stay out of commits through `.git/info/exclude` unless you choose to share them. The test plan and release checklist go in `docs/` because they are meant to be kept.

<img src="assets/divider.svg" alt="" width="100%">

## Repository layout

```text
daddy-claude/
├── .claude-plugin/     plugin.json and marketplace.json
├── agents/             planner, evaluator, reviewer, security-auditor, critic
├── assets/             hero animation, icon, tagline, gears, divider, demo, social preview
├── hooks/              hooks.json and the hook scripts
├── scripts/install.sh  copy skills into any skills directory
├── docs/GUIDE.md       a first session, step by step
├── skills/             37 skills, each a folder with SKILL.md
│   ├── daddy/          router, repo vetting, catalog
│   ├── luffy/          profiler, slop scanner, lessons
│   ├── test-plan/      per-project test plan
│   ├── security/       per-project scanner plan
│   ├── launch/         readiness scorecard, deploy patterns
│   ├── grill-me/       question bank and brief
│   ├── unslop/         prose scanner
│   ├── help/           explainer and example prompts
│   └── ...
└── tests/              pytest suite and sample projects
```

<img src="assets/divider.svg" alt="" width="100%">

## Development

```bash
pip install pytest ruff
python -m pytest -q                                   # 160 tests
ruff check . && ruff format --check .
python skills/skill-forge/scripts/validate.py skills  # every skill passes with no warnings
python skills/help/scripts/explain.py --check         # every skill has a group and example prompts
```

CI runs these on Python 3.10, 3.12 and 3.13 on Linux and on macOS, and scans the toolkit with its own slop scanner and the docs with its own prose scanner. See [CONTRIBUTING.md](CONTRIBUTING.md) to add a skill or a rule.

<img src="assets/divider.svg" alt="" width="100%">

## Credits and license

The code, skills and docs were written for this project, and the design learned from public work by others, credited in [CREDITS.md](CREDITS.md). The title animation and icon are fan art supplied by the repository owner. They are not original to this project, and their rights stay with their owners.

Daddy Claude is an independent community project. It is not affiliated with or endorsed by Anthropic.

Released under the [MIT License](LICENSE).

<p align="center">
  <img src="assets/icon-256.png" alt="Daddy Claude icon: a straw-hat figure sitting on a cliff under a glowing sun" width="128">
  <br>
  <sub>Made by <a href="https://github.com/luffyxak">luffyxak</a></sub>
</p>
