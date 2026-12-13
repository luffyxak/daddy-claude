---
name: ci-fix
description: Get a branch or pull request to green CI by reading the real failure, fixing one cause at a time, pushing, and re-checking every attached check until all pass. Uses the GitHub CLI for status and logs, separates real failures from flaky ones, and never skips tests or hooks to get green. Use when CI is red, "fix CI", "make the checks pass", "why did the build fail", or after pushing a PR.
---

# CI fix

Red CI blocks everyone who touches the branch. The fastest way to green is to read the first real error, fix that cause, and check again. Guessing at several fixes at once makes the next failure harder to read.

## 1. See every check

```bash
gh pr view --json number,url,headRefName          # the PR for this branch
gh pr checks --json name,state,bucket,link,workflow  # all attached checks, not only Actions
```

`gh pr checks` is the source of truth. `gh run list` misses checks from other apps. With no PR, use `gh run list --branch <branch> --limit 5`.

If checks are still running, wait on them instead of polling by hand:

```bash
gh pr checks --watch --fail-fast
```

## 2. Read the first real error

```bash
gh run view <run-id> --log-failed | head -200
```

Find the first error, not the last line. Later errors are often caused by the first. Write it down in one line: the job, the command, the file and the message.

Reproduce it locally with the same command the workflow runs (read the `run:` step in `.github/workflows/`). Match the versions the job uses when the failure looks environment-specific.

## 3. Fix one cause

- The smallest change that fixes the cause. Run the failing command locally until it passes.
- A failure unrelated to this branch that is already fixed on the main branch: merge or rebase the main branch rather than copying the fix in.
- Flaky: rerun once (`gh run rerun <run-id> --failed`). If it passes, report it as flaky with both run links. If it fails the same way twice, it is real.
- Never skip or delete a test, add `--no-verify`, loosen a lint rule or mark a check optional to get green. If a test is wrong, fix the test and say why in the commit.

## 4. Push and repeat

Commit with a message that names the failure ("Fix flaky order of results in search test"), push, and go back to step 1. The set of checks can change after a push, so re-read the whole list each time.

Stop and report after three rounds on the same failure without progress. Include what you tried and the latest log excerpt.

## Report

- The failing check and its root error, in one line each.
- The fixes in the order you made them.
- Final status of every check, and the PR link.
- Anything flaky, with run links.
