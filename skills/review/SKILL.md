---
name: review
description: Review a diff, branch or pull request for real defects the way a strong senior reviewer does, ranked by severity with file and line evidence, then run a skeptical second pass that drops weak findings. Use when asked to review code, check a PR, look over changes before merging, or give a second opinion on a change.
---

# Review

A useful review finds the few things that would hurt in production and says them clearly. A noisy review lists forty nits and buries the one bug. Optimise for the reader's time.

## 1. Scope

Work out what to review:

- Uncommitted work: `git diff HEAD`
- A branch: `git diff $(git merge-base main HEAD)...HEAD`
- A pull request: its diff and description (`gh pr diff <n>`, `gh pr view <n>`)

Read the description or task first, so you can judge whether the change does what it claims. Read `.luffy/profile.md` if it exists: house rules are part of the bar.

## 2. Understand before judging

For each changed file, read enough of the surrounding code to know what calls it and what it calls. Most real bugs are in the interaction between the changed lines and the unchanged ones: a caller that now gets `None`, a second code path that skipped the new validation.

## 3. Look for these, in this order

1. **Correctness.** Wrong logic, off-by-one, inverted conditions, unhandled `null`/empty/error cases, race conditions, wrong units, timezone and encoding mistakes, resource leaks.
2. **Security.** Injection (SQL, shell, template, path), missing authorization checks, secrets in code or logs, unsafe deserialization, SSRF, trusting client input. For a deep pass use the `security` skill.
3. **Data and compatibility.** Migrations that lock or lose data, changed public APIs or formats without updating callers, missing backfills.
4. **Tests.** Does a test fail if the change is broken? Are edge cases and error paths covered?
5. **Design.** Code in the wrong layer, duplication of an existing helper, a new pattern where the codebase has one already.
6. **Clarity.** Misleading names, dead code, comments that narrate or lie. Run `luffy`'s `scripts/slop.py` if available.

Skip pure style points the formatter or linter would catch.

## 4. Write findings

One entry per finding:

```
[severity] path/to/file.py:42  <one-line summary>
Why it matters: <the concrete failure, with an input or scenario that triggers it>
Suggested fix: <the smallest change that fixes it>
Confidence: high | medium | low
```

Severity:

- **blocker**: wrong behavior, data loss, security hole, or breaks callers. Must fix before merge.
- **major**: likely bug in a realistic case, or a missing test for risky logic.
- **minor**: real but low-impact issue, or a maintainability cost.
- **nit**: optional. Include at most three.

## 5. Skeptical second pass

Before reporting, challenge every blocker and major finding as if you were the author defending the code:

- Is there a guard elsewhere that makes this impossible? Check.
- Is the triggering input actually reachable?
- Is the severity inflated? Rate by the preconditions an attacker or user needs, not by the bug category.

Drop findings that do not survive. Lower confidence where you could not confirm. If the platform allows subagents, run this pass as a separate reviewer (`agents/critic.md`) that sees only the findings and the code.

## 6. Summarise

Open with the verdict: approve, approve with fixes, or request changes, and the count by severity. Then the findings, highest severity first. End with anything you could not check (for example, behavior that needs a running service).

When posting to a code host, only post if the owner asked, and keep inline comments to blockers and majors.
