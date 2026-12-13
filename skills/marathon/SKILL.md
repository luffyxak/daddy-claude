---
name: marathon
description: Run a long, multi-session build to completion with a planner, a builder and an independent evaluator that communicate through files, agree on a contract before each chunk of work, and can survive context resets. Use for autonomous builds that take hours, "build the whole app", "keep going until it's done", overnight or unattended work, or any task too large for one context window.
---

# Marathon

Long autonomous builds fail in predictable ways:

- **Drift.** As the context fills, the builder loses the thread and starts redoing or contradicting earlier work.
- **Premature wrap-up.** Near what it believes is the end of its context, the builder declares victory early.
- **Self-grading.** Asked to judge its own work, a model praises it, even when a person can see it is broken.

Marathon answers each one: state lives in files instead of memory, every chunk of work starts from a written contract, and a separate evaluator with a skeptical brief decides whether the chunk passes.

Every part of this harness encodes an assumption about what the model cannot do alone. Use the lightest version that works: if a task fits comfortably in one session, skip the contracts; if the model handles a chunk reliably, skip the evaluator for it. Add structure back when you see the failure it prevents.

## The workspace

Create `.marathon/` at the repo root (add it to `.git/info/exclude` unless the owner wants it committed):

```
.marathon/
  spec.md          product spec and build plan (from the plan skill)
  progress.md      the single source of truth for where the build stands
  contracts/       one file per chunk: what will be built and how it will be checked
  reviews/         the evaluator's verdict for each chunk
  decisions.tsv    one row per decision, with the reason and what was rejected
  handoff.md       written before any context reset or session end
```

Templates for progress, contracts, reviews and the handoff are in [assets/](assets/); the spec follows the `plan` skill's format. Copy them; do not write from a blank page.

## Roles

Run each role as a separate agent or subagent where the platform allows, so the evaluator never sees the builder's reasoning, only its output.

| Role | Reads | Writes | Brief |
|---|---|---|---|
| Planner | the request, the codebase profile | `spec.md` | Be ambitious about what the product should do, restrained about how. See the `plan` skill. |
| Builder | `spec.md`, `progress.md`, the current contract, `handoff.md` | code, commits, `progress.md` | One chunk at a time. Follow the `luffy` rules. Self-check before handing over. |
| Evaluator | the contract, the running software, the diff | `reviews/NN.md` | Try to break it. Exercise the real thing the way a user would. Pass only what meets every criterion. |

The `agents/planner.md` and `agents/evaluator.md` definitions in this toolkit carry these briefs.

## The loop

1. **Plan.** Produce `spec.md`. Initialise `progress.md` with every step unchecked.
2. **Contract.** For the next unfinished step, the builder proposes `contracts/NN-<slug>.md`: what it will build, and a numbered list of testable criteria ("POST /orders with an empty cart returns 422 and creates no row"). The evaluator reviews the proposal and adds what is missing. Iterate until both agree. Granular is good: 15 to 30 criteria for a substantial chunk is normal.
3. **Build.** The builder implements against the contract, runs the project's checks, commits with a clear message, and updates `progress.md`.
4. **Evaluate.** The evaluator starts the software, works through every criterion, and probes edge cases the contract implies: empty input, bad input, double submit, refresh mid-flow, the second user. It writes `reviews/NN.md` with PASS or FAIL per criterion, plus file and line evidence for each failure.
5. **Decide.** All criteria pass: mark the step done and move on. Any failure: the builder fixes exactly what the review lists and the evaluator re-checks. After three failed rounds on the same criterion, stop and record it as a blocker in `progress.md` with what was tried.
6. **Repeat** until every step is done or only blockers remain. Then run a final whole-product evaluation against the spec, not just the last contract.

## Logging decisions

Every choice a later session might question goes in the decision log the moment it is made: a library, a data shape, a cut from scope, a workaround. A fresh session reads the log before changing direction, so it does not reopen settled questions or quietly undo them.

```bash
python3 <this-skill-dir>/scripts/decision_log.py add "Store money as integer cents" --why "float rounding broke totals" --rejected "Decimal column" --step 3
python3 <this-skill-dir>/scripts/decision_log.py list
```

To reverse a decision, add a new one with `--replaces <id>` and the reason; the old row stays as history.

## Keeping the evaluator honest

Out of the box an evaluator finds real problems and then talks itself into approving anyway. Counter that in its brief and in how you read its output:

- It grades against the contract's criteria, one by one, never on overall impression.
- Each criterion has a hard threshold. One failure fails the chunk.
- "Works but minor issue" is a FAIL with a note, not a PASS with a note.
- It must exercise behavior (run the tests, hit the endpoint, click through the UI with a browser tool), not read the code and infer.
- Read its reviews. When its judgment disagrees with yours, tighten its brief with the specific case. A few rounds of this matter more than any initial prompt.

Executable evidence beats argument: a failing test, a curl transcript, a screenshot. Prefer criteria that produce one.

## Surviving context limits

Before a session ends or the context is reset, the builder writes `handoff.md` (see the `handoff` skill): what is done, what is in progress, the exact next action, and anything surprising. A fresh session starts by reading `handoff.md`, `progress.md`, the decision log and the current contract, then running the test suite to confirm the state on disk matches the notes.

Never rely on memory of a previous session. If it is not in a file or in git, it did not happen.

## Stopping

Stop and report when:

- every step in `progress.md` is done and the final evaluation passes, or
- the remaining steps are blocked on something only a person can provide (credentials, a product decision, paid access), or
- the owner's budget or time limit is reached.

The report lists what was built, what passed evaluation, open blockers, and how to run the result.
