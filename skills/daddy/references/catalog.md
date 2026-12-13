# Catalog

Everything daddy-claude ships, what each piece is for, and the chains that combine them.

## Skills

| Skill | Use it for | Typical trigger |
|---|---|---|
| `daddy` | the front door: routes any ask, picks the gear, finds outside tools | "daddy", "do it all", unsure what applies |
| `luffy` | profile any project, keep changes in its style, scan for slop, keep per-project lessons | starting in a repo, "keep it clean" |
| `gear-2nd` | one focused change, proven and clean | small fix or feature in one module |
| `gear-3rd` | planned, independently reviewed, security-checked change with a PR | cross-module work, auth, payments, data |
| `gear-4th` | multi-session build with contracts and an evaluator that runs the app | a feature too big for one session |
| `gear-5th` | idea to deploy-ready release candidate with a red-team pass | "build the whole app", "go all out" |
| `plan` | spec and a plan whose every step ends at a runnable check | "plan", "scope", "spec" |
| `marathon` | planner, builder and evaluator loop that survives context resets | long autonomous builds |
| `test-plan` | every test layer a project needs, written, built and run | "test everything", "test strategy" |
| `tdd` | red, green, refactor for one behavior | "write the test first" |
| `verify` | prove a change works with commands and direct use | before "done" |
| `debug` | reproduce, isolate, fix the cause, add the regression test | "bug", "broken", "failing" |
| `review` | severity-ranked review of a diff with a skeptical second pass | "review this PR" |
| `security` | baseline scanners, threat model, verified findings, patches | "security review", "is this safe" |
| `perf` | target, benchmark, profile, keep only measured wins | "slow", "faster", "memory" |
| `launch` | readiness scorecard, deploy setup, release checklist with rollback | "deploy", "production ready", "ship" |
| `refactor` | behavior-preserving structural change in small verified steps | "clean up", "restructure" |
| `deslop` | remove AI-sounding filler from code, comments and docs | "no AI slop", "make it human" |
| `git-ship` | logical commits, messages in the repo's style, PR descriptions | "commit", "open a PR" |
| `docs` | READMEs, guides and API docs checked against the code | "write docs", "update the README" |
| `ui-critic` | strict design review in a real browser with fix rounds | "make it look better" |
| `handoff` | a note that lets a fresh session continue | context filling, end of day |
| `skill-forge` | write and validate new skills | "make a skill for" |

## Agents

| Agent | Role | Used by |
|---|---|---|
| `planner` | expands a short ask into a spec and milestones | `plan`, `marathon`, gears 4th and 5th |
| `evaluator` | runs the app and grades it against the contract with evidence | `marathon`, gears 4th and 5th |
| `reviewer` | reviews a diff it did not write | `review`, gears 3rd to 5th |
| `security-auditor` | verifies or kills one security candidate at a time | `security`, gear 5th red team |
| `critic` | attacks findings, plans and results to drop the weak and find the missed | gears 3rd to 5th |

## Hooks

| Hook | When | What it does |
|---|---|---|
| `guard_bash.py` | before every shell command | blocks a short list of destructive commands (`DADDY_GUARD=off` to disable) |
| `slop.py --hook` | after every edit | flags slop in the edited file (`DADDY_SLOP=off`, `warn` or `strict`) |
| `session_start.py` | session start | points at the profile, refreshes it when stale, shows the project's lessons and any handoff note |
| `pre_compact.py` | before compaction | writes a fallback handoff note with git state |

## Chains

| Ask | Chain |
|---|---|
| Fix a bug | luffy, debug, verify, git-ship |
| Add a feature | luffy, plan, tdd, verify, review, git-ship |
| Test this project | luffy, test-plan, verify |
| Is it secure | luffy, security |
| Ready for production | luffy, test-plan, security, launch |
| Make it faster | luffy, perf, verify |
| Clean up code | luffy, refactor, deslop, verify |
| Build an app | gear-5th (which runs plan, marathon, test-plan, security, perf, launch, docs, ui-critic) |
| Polish a UI | luffy, ui-critic, verify |
| New to this repo | luffy, then the task's chain |
| Need a tool we do not have | daddy step 4: search, vet with `vet_repo.py`, propose, install only on the user's yes |
