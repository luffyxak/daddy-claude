---
name: correct
description: Stop agents from repeating the same mistakes in a repo by making each mistake impossible or caught automatically, trying the strongest fix first (structure, then types, then a lint or CI check whose error names the fix, then a test) and writing docs only for judgment calls. Each new check is proven against a real past mistake, and a rule table records what enforces what. Use when the user keeps correcting the same thing, "stop doing X", "agents keep breaking Y", or after reflect produces a backlog.
---

# Correct

A rule in a markdown file is a request. A failing check is a guarantee. When the same mistake happens twice, move it from the first kind to the second.

Assume every contributor is an agent that sees only the files it opened, copies the nearest example, and takes the shortest path that compiles. Shape the repo so the change that looks right from one file is right for the whole repo.

## 1. Find the mistake classes

Read recent commits, reverts, review comments, `.luffy/lessons.md`, AGENTS.md or CLAUDE.md, and comments that explain workarounds. Group the mistakes into classes ("imports the database client directly instead of the repository", "adds an endpoint without an auth check"). A class counts once it happened twice.

## 2. Fix each class at the highest level that works

1. **Structure.** Remove the possibility. One owner per piece of state, one supported way per task. Make internals private so the wrong import fails. Replace hand-synced lists with one source of truth. Delete the old way and the dead code an agent would copy.
2. **Types.** Make the bad state impossible to write: distinct types for ids, parsed input types at boundaries, exhaustive enums.
3. **A check whose error names the fix.** A lint rule, a grep in CI, or a small script. The message says what to use instead: "Import `db` from `src/data/repo.ts`, not `src/data/client.ts`." If the pattern already exists in many places, fail only on new occurrences.
4. **A test** of the behavior, when the mistake is about what the code does.
5. **Docs** last, and only for judgment calls that no check can make. Nothing fails when an agent skips docs.

## 3. Prove each check

Show the new check failing on a real past instance of the mistake (check out the old commit, or reintroduce it in a scratch branch), then passing on the fixed code. Run it the same way locally and in CI. An exception goes on the offending line with the reason and a date to revisit.

One commit per class, so each fix can be reviewed and reverted on its own.

## 4. Keep the rule table

Keep a table in AGENTS.md (or CLAUDE.md) that pairs each rule with what enforces it:

| Rule | Enforced by |
|---|---|
| Only `repo.ts` talks to the database | `scripts/check-imports.sh` in CI |
| Every route checks auth | `tests/auth-coverage.test.ts` |
| Prefer composition over inheritance in UI | Docs only (judgment) |

When the user corrects you again on a rule that is already in the table and nothing enforces it, that is a repeat: fix it at a higher level in the same change. Remove a rule once its mistake cannot happen anymore.

## Report

For each class: the evidence (commits or comments), the level you chose, why a higher level did not work, and the proof that the check fails on the old mistake.
