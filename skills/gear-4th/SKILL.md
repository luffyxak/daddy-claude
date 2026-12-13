---
name: gear-4th
description: Gear 4th, the marathon mode: everything in Gear 3rd run as a multi-session build loop with a planner, a builder and an evaluator that runs the real app, a signed contract per milestone, the full test plan including end-to-end, a security review of the feature, a performance budget, a launch-readiness check and handoff notes that survive context resets. Use when the user says "gear 4th" or "gear 4", or for a feature or app too large for one session.
---

# Gear 4th: marathon

Gear 3rd checks the code. Gear 4th checks the product: an evaluator uses the running app the way a user would, against a contract agreed before each milestone, and the work carries across sessions through files instead of memory.

## What it adds to Gear 3rd

| Addition | How |
|---|---|
| Milestones with contracts | `marathon`: the planner splits the spec into milestones; builder and evaluator agree on a contract of checkable criteria before each one starts |
| An evaluator that runs the app | `agents/evaluator.md` starts the app, drives it (browser tools, curl, the CLI) and grades each criterion with evidence; it never reads the builder's claims as proof |
| The full test plan | `test-plan` for the whole feature, every `must` layer built and run, end-to-end journeys included |
| Security review of the feature | `security` full pipeline: threat model, hunt by focus area, separate verification, regression tests |
| Performance budget | `perf` steps 1 and 2: a target and a benchmark for the feature's hot path, checked each milestone |
| UI judged by a design lead | `ui-critic` when the feature has a screen |
| Launch readiness | `launch` step 1 at the end: no FAILs, each WARN explained |
| A decision log | `marathon/scripts/decision_log.py`: every choice a later session might question, with the reason and what was rejected |
| Proof-only adversarial review | `challenge` on each milestone's diff: three reviewers attack from different angles and only findings they can prove count |
| Survives resets | `handoff` at every milestone and before any compaction; the PreCompact hook writes a fallback note |

## The loop

1. Gear 3rd steps 1 to 3, with the whole feature as scope. Show the user the spec and milestone list before building; this is the first checkpoint.
2. For each milestone, run the `marathon` loop: contract, build in Gear 2nd steps, evaluate against the running app, fix, re-evaluate. A milestone passes only when every criterion passes with evidence. Log decisions as they are made.
   When the build stalls on a mechanical finish line (a test suite, a lint run), `loop` can grind it out with a cap.
3. After each milestone: run `challenge` on the milestone's diff and fix what it proves, then update the progress file, the test plan results and the handoff note, and record lessons.
4. After the last milestone: the full test plan run, the security review, the performance check, `ui-critic` if there is UI, then reviewer and critic on the whole branch.
5. `launch` step 1, then `git-ship`.

## Checkpoints with the user

Stop and ask at: the spec and milestones, any change to the agreed scope, any new dependency or service, and before anything leaves the machine (push, deploy, publish, paid API).

## Shift up when

The user wants the whole product taken from idea to a release candidate. Continue with [gear-5th](../gear-5th/SKILL.md).

## Done means

Per milestone: the contract and its evidence. At the end: the Gear 3rd report plus the test plan results table, the security report, performance before and after against the budget, the readiness scorecard and the handoff note's path.
