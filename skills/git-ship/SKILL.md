---
name: git-ship
description: Turn finished work into clean history and a reviewable pull request - split changes into logical commits, write messages in the repo's own style, name branches, write PR descriptions reviewers can act on, and handle rebases safely. Use when asked to commit, write a commit message, open or describe a PR, clean up history, split a commit, squash, rebase, or "ship it".
---

# Git ship

History is documentation that never goes stale. A reviewer reads the PR once; a maintainer reads `git log` and `git blame` for years.

## Before committing

1. `git status` and `git diff`: know exactly what is in the working tree. Nothing goes in a commit that you did not mean to change.
2. Run the project's checks (the `verify` skill). Do not commit red unless the user asked for a work-in-progress commit.
3. Look at recent history to learn the house style: `git log --oneline -20`. Note whether it uses Conventional Commits (`feat(api): ...`), ticket prefixes (`ABC-123: ...`), capitalization and subject length. The `luffy` profile records these.

## Split into logical commits

One commit, one reason to exist. A good commit can be reverted alone without breaking the build.

- Separate refactors from behavior changes, formatting from logic, dependency bumps from code that uses them.
- Stage by hunk when a file holds two concerns: `git add -p`.
- Order commits so each one builds and passes tests: groundwork first, then the change, then cleanup.
- If the work is one small coherent change, one commit is right. Do not split for the sake of it.

## Commit messages

Follow the house style. Without one, use:

```
<imperative summary, about 50 chars, no period>

<why this change: the problem, the constraint, the decision.
What changed only if the diff does not make it obvious.
Wrap at 72 columns.>

Refs: <ticket or issue, if any>
```

- The subject says what the commit does when applied: "Reject refunds above the original charge", not "Fixed bug" or "Updates".
- The body explains why. The diff already shows what.
- No narration of your process ("I tried X, then Y"), no lists of every file touched.

## Branches

Use the house pattern if there is one (`feature/`, `fix/`, `user/topic`). Otherwise `<type>/<short-topic>`, lowercase with hyphens. Never commit directly to the default branch unless the project works that way and the user asked.

## Pull request descriptions

Use the repository's PR template if it has one. Otherwise:

```markdown
## What and why
One or two paragraphs: the problem, the approach, and anything surprising.

## How to review
Where to start reading, which files are mechanical, what deserves the closest look.

## Verification
Commands run and their result. Manual checks with steps. Screenshots for UI changes.

## Risk
What could break, who is affected, how to roll back. Migrations and flags called out.
```

Keep it honest: list what you did not test. Link the issue. Keep the description current if the PR changes during review.

## Rewriting history safely

- Rewrite only your own unpublished or feature-branch commits. Never force-push a shared branch such as `main` or `release/*`.
- Use `git push --force-with-lease`, never plain `--force`, so you do not overwrite someone else's push.
- Before an interactive rebase, note the current commit (`git rev-parse HEAD`) so you can return with `git reset --hard <sha>` if it goes wrong. `git reflog` is the safety net.
- To fold review fixes into the right commits: `git commit --fixup=<sha>` then `git rebase -i --autosquash <base>`.

## Done

- `git log --oneline <base>..HEAD` reads like a short, sensible story.
- Every commit builds; the tip passes the full check suite.
- The PR description lets a reviewer start without asking you anything.
