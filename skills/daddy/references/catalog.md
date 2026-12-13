# Catalog

Everything daddy-claude ships, what each piece is for, and the chains that combine them.

## Skills

| Skill | Use it for | Typical trigger |
|---|---|---|
| `daddy` | the front door: routes any ask, picks the gear, finds outside tools | "daddy", "do it all", unsure what applies |
| `help` | explains every skill, agent and hook with example prompts | "help", "what does X do", "which skill for" |
| `grill-me` | asks the questions that decide a project, one at a time, and saves a brief | "grill me", a vague idea, a new project |
| `luffy` | profile any project, keep changes in its style, scan for slop, keep per-project lessons | starting in a repo, "keep it clean" |
| `gear-2nd` | one focused change, proven and clean | small fix or feature in one module |
| `gear-3rd` | planned, independently reviewed, security-checked change with a PR | cross-module work, auth, payments, data |
| `gear-4th` | multi-session build with contracts and an evaluator that runs the app | a feature too big for one session |
| `gear-5th` | idea to deploy-ready release candidate with a red-team pass | "build the whole app", "go all out" |
| `plan` | spec and a plan whose every step ends at a runnable check | "plan", "scope", "spec" |
| `sharpen` | rewrites a request into the deeper version a top professional would ask for | "sharpen this", "what am I missing" |
| `marathon` | planner, builder and evaluator loop with a decision log, surviving context resets | long autonomous builds |
| `loop` | repeats one prompt until a done promise or an iteration cap | "loop until the tests pass" |
| `arena` | several independent attempts graded on a rubric, best one kept and improved | "try a few ways", "best of 3" |
| `explain` | how code works, why it is built that way, or a plain lesson on it | "how does X work", "why is it like this" |
| `recall` | recap of recent work from git, where work left off, past decisions | "what did I do this week", "standup" |
| `test-plan` | every test layer a project needs, written, built and run | "test everything", "test strategy" |
| `tdd` | red, green, refactor for one behavior | "write the test first" |
| `verify` | prove a change works with commands, direct use and a baseline; ends with a verdict | before "done" |
| `debug` | reproduce, isolate, fix the cause, add the regression test | "bug", "broken", "failing" |
| `review` | severity-ranked review of a diff with a skeptical second pass | "review this PR" |
| `challenge` | three adversarial reviewers; only findings they can prove count | "try to break it", "adversarial review" |
| `blast-radius` | what a change can break, and proof of the one fact its safety rests on | "safe to merge?", "what could this break" |
| `ci-fix` | reads the real CI failure, fixes one cause at a time until all checks pass | "CI is red", "fix the build" |
| `security` | baseline scanners, threat model, verified findings, patches | "security review", "is this safe" |
| `perf` | target, benchmark, profile, keep only measured wins | "slow", "faster", "memory" |
| `launch` | readiness scorecard, deploy setup, release checklist with rollback | "deploy", "production ready", "ship" |
| `refactor` | behavior-preserving structural change in small verified steps | "clean up", "restructure" |
| `deslop` | remove machine-written tells from code and comments | "no AI slop", "clean up generated code" |
| `unslop` | scanner and rules for AI-sounding prose in docs, READMEs and messages | "unslop", "sounds like AI" |
| `git-ship` | logical commits, messages in the repo's style, PR descriptions | "commit", "open a PR" |
| `docs` | READMEs, guides and API docs checked against the code | "write docs", "update the README" |
| `ui-critic` | strict design review in a real browser with fix rounds | "make it look better" |
| `handoff` | a note that lets a fresh session continue | context filling, end of day |
| `skill-forge` | write and validate new skills | "make a skill for" |
| `reflect` | turns a session's corrections and discoveries into lessons and proposed edits | "reflect", "remember this for next time" |
| `correct` | makes a repeated mistake impossible with structure, types or a check | "it keeps doing X", "stop this for good" |
| `agent-ready` | scores and fixes how well an agent can work in a repo | "is this repo agent friendly" |

## Agents

| Agent | Role | Used by |
|---|---|---|
| `planner` | expands a short ask into a spec and milestones | `plan`, `marathon`, gears 4th and 5th |
| `evaluator` | runs the app and grades it against the contract with evidence | `marathon`, gears 4th and 5th |
| `reviewer` | reviews a diff it did not write | `review`, `challenge`, `blast-radius`, gears 3rd to 5th |
| `security-auditor` | verifies or kills one security candidate at a time | `security`, gear 5th red team |
| `critic` | attacks findings, plans and results to drop the weak and find the missed | gears 3rd to 5th, `arena` |

## Hooks

| Hook | When | What it does |
|---|---|---|
| `guard_bash.py` | before every shell command | blocks a short list of destructive commands (`DADDY_GUARD=off` to disable) |
| `slop.py --hook` | after every edit | flags slop in the edited file (`DADDY_SLOP=off`, `warn` or `strict`) |
| `session_start.py` | session start | points at the profile, refreshes it when stale, shows lessons, the brief, an active loop and any handoff note |
| `loop.py` | when the agent tries to stop | during an active loop, feeds the prompt back until the done promise or the cap (`DADDY_LOOP=off` to disable) |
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
| Vague new project | grill-me, sharpen, plan, then the gear that fits |
| CI is red | ci-fix, verify |
| Safe to merge? | blast-radius, challenge |
| Understand code | explain (how, why or teach) |
| End of a long session | reflect, handoff |
| Same mistake again | correct |
| Hard-to-undo design choice | arena |
| Need a tool we do not have | daddy step 4: search, vet with `vet_repo.py`, propose, install only on the user's yes |
