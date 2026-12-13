---
name: gear-5th
description: Gear 5th, the full release mode: takes a product from idea to a deploy-ready release candidate. Everything in Gear 4th plus discovery and a written spec the user approves, recorded architecture decisions, every test layer the project needs, a full threat-modelled security review, performance targets, docs, a release checklist with rollback, and a final red-team pass by agents that try to break it. Stops before deploy for the user's yes. Use when the user says "gear 5th", "gear 5" or "go all out", or wants an app or major release built end to end.
---

# Gear 5th: release

The top gear. Nothing is assumed working until something independent has tried to break it, and the result is a release candidate someone could deploy today. It takes the longest and asks the user at the points that matter.

## What it adds to Gear 4th

| Addition | How |
|---|---|
| Discovery before design | `grill-me`: one question at a time about goal, users, scope, data, integrations, quality and delivery, saved to `.luffy/brief.md`; anything unanswered becomes a stated assumption |
| A spec the user signs off | `plan` at full depth: user journeys, non-goals, acceptance checks, risks |
| Best of several attempts | `arena` for the decisions that are hardest to undo (data model, API shape, the main screen): three independent attempts graded on a rubric written first |
| Recorded decisions | `docs/decisions/NNNN-title.md` for each choice that would be expensive to reverse (stack, database, auth, hosting), with the options weighed |
| Every test layer that fits | `test-plan` for the whole project, all `must` and `should` layers built and run, including load and accessibility where they apply |
| Full security review | `security` steps 0 to 6 on the whole system, every High challenged, the report kept out of public commits until fixed |
| Performance targets | `perf` targets for the main journeys, measured against production-like data |
| Deploy-ready | `launch` in full: gaps closed, deploy setup added, `docs/release.md` with verification and rollback |
| Documentation | `docs`: README, setup, configuration, operations; every command in them run once |
| Red team | a final round where `agents/critic.md`, `agents/security-auditor.md` and `agents/evaluator.md` each try to break the release candidate from their angle, in separate contexts |

## Phases and checkpoints

1. **Discover** with `grill-me` and write assumptions. Checkpoint: the user confirms or corrects them.
2. **Specify** (`plan`, after `sharpen` on the request) and **decide** (decision records, with `arena` for the riskiest choice). Checkpoint: the user approves the spec and the stack.
3. **Build** in the Gear 4th loop, milestone by milestone, with test plan, security and performance checked at each.
4. **Harden**: full test plan run, full security review, performance against targets, `ui-critic` for UI, accessibility.
5. **Prepare release**: `launch` until no FAILs, docs, release checklist, `git-ship`.
6. **Red team**: three independent attempts to break it; fix what they confirm and re-run the affected checks.
7. **Hand over**. Checkpoint: the user decides whether and where to deploy. Gear 5th never deploys, publishes or spends money on its own.

## Honest limits

Gear 5th is more thorough, not infallible. Tests prove what they cover, scanners find known patterns, and the red team works within the time it has. The final report says plainly what was not tested and why, so the user decides with the gaps in view.

## Done means

A release report: what was built against the spec, the decision records, the test plan with results per layer, the security report summary, performance against targets, the readiness scorecard, the release checklist, the red team's findings and their fixes, and a short list of known gaps.
