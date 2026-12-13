---
name: gear-3rd
description: Gear 3rd, the reviewed mode: everything in Gear 2nd plus a written plan, a test plan for the touched area, a security pass on the changed surface, independent review and critic agents that did not write the code, and clean commits with a pull request. Use when the user says "gear 3rd" or "gear 3", or for a feature or fix that crosses modules or touches auth, payments, personal data or a public API.
---

# Gear 3rd: reviewed

Gear 2nd trusts the author to check their own work. Gear 3rd does not: the code is planned before it is written and judged by agents that did not write it. Use it for work where a missed bug costs real users something.

## What it adds to Gear 2nd

| Step | Skill or agent | Output |
|---|---|---|
| Plan before code | `plan` | a short spec with acceptance checks; for risky changes, show it to the user before building |
| Test the touched area, not just the change | `test-plan` (scoped to the affected modules) | the layers that apply: unit, integration, contract, authorization |
| Know what the change can break | `blast-radius` on the diff before review | the one safety fact the change relies on, proven, plus the risks it rates |
| Security pass on what changed | `security` step 0 plus steps 2 to 3 on the changed entry points | baseline scan results and verified findings |
| Independent review | `agents/reviewer.md`, given only the diff and the plan | ranked findings with file and line |
| Skeptical second look | `agents/critic.md` on the reviewer's findings and on the plan's acceptance checks | weak findings dropped, missed ones added |
| Ship it cleanly | `git-ship` | logical commits in the repo's style and a PR description reviewers can act on |

## Order

1. Gear 2nd step 1 (know the house).
2. `plan`: spec, acceptance checks, the files likely to change. If a check cannot be run, rewrite it until it can.
3. `test-plan` scoped to the area: list the scenarios that would hurt most if broken.
4. Build with Gear 2nd steps 2 to 5, one acceptance check at a time.
5. `security` on the changed surface.
6. `blast-radius` on the diff: find and prove the one fact the change's safety rests on.
7. Hand the diff to the reviewer, then the critic. Fix every confirmed finding and re-run `verify`. Two rounds at most; anything still disputed goes to the user with both sides.
8. `git-ship`. Do not push or open a pull request where the user has not asked for one; prepare it and say it is ready.
9. Record lessons.

## Shift up when

The work will not fit in one session, needs a running app to judge (a UI flow, a multi-service feature), or the user wants it taken to release. Continue with [gear-4th](../gear-4th/SKILL.md).

## Done means

The Gear 2nd report, plus: the plan's acceptance checks with pass or fail each, the security result, reviewer and critic findings with what happened to each, and the branch or PR.
