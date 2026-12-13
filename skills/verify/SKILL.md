---
name: verify
description: Prove a change works before calling it done, with evidence a reviewer can check. Finds the project's real build, test, lint and typecheck commands, runs them, exercises the changed behavior directly, and reports exactly what passed and what could not be checked. Use before saying "done", "fixed" or "works", before committing or opening a PR, after a refactor, or when asked to verify, double-check or make sure.
---

# Verify

"It should work now" is a guess. Verification turns the guess into evidence, or finds the bug before someone else does.

## 1. Know what to run

Use the commands in `.luffy/profile.md` if it exists (the `luffy` skill makes it). Otherwise find them in this order and stop at the first source that answers:

1. Contributor docs: CLAUDE.md, AGENTS.md, CONTRIBUTING.md, README "Development" sections.
2. CI workflows: the `run:` steps are what the project actually requires.
3. Task runners: `package.json` scripts, Makefile, justfile, tox/nox, Taskfile.
4. The stack's defaults: `pytest`, `go test ./...`, `cargo test`, `npm test`.

## 2. Run the ladder

Go from cheapest to most expensive and stop to fix at the first failure:

1. **Format and lint** on the changed files.
2. **Typecheck** or compile.
3. **Targeted tests**: the tests for the code you touched. Add one if the behavior is new or the bug had no test.
4. **Full test suite**, or the largest part of it that runs in reasonable time here.
5. **Build** the artifact if the project has a build step.
6. **Exercise the behavior directly**: run the CLI with real arguments, call the endpoint with curl, open the page in a browser tool and do the user's action, run the script on a real input. Tests prove what they test; this proves the feature.

Read the output, not just the exit code. Watch for new warnings, skipped tests and tests that pass because they no longer run anything.

## 3. Check that the tests can fail

For a bug fix, revert the fix (or stash it), run the new test and confirm it fails, then restore. A test that passes on broken code proves nothing.

For new behavior, ask: if I deleted the core line of this change, would a test fail? If not, the coverage is decorative.

## 4. Compare against a baseline when the claim is "better"

For a claim like "faster", "smaller", "fewer errors" or "fixes the flaky test", one run proves little. Measure the same thing before and after:

1. Check out the base (`git stash` or a worktree on the base commit) and run the measurement there.
2. Run it on the change, the same way, the same number of times. Three runs at least for anything noisy; for a flaky test, run it 20 to 50 times on each side.
3. Report both numbers side by side. A difference smaller than the run-to-run spread is no difference.

## 5. Look at the diff once more

```bash
git status
git diff
```

- Only intended files changed. No scratch files, backups, debug output or stray formatting.
- Nothing disabled to get to green: no skipped tests, loosened config, `--no-verify`, `# type: ignore` on new code.
- If the `luffy` skill is installed, run its `scripts/slop.py`.

## 6. Report honestly

Start the report with one verdict:

- **VERIFIED**: every claim was checked by a command or a direct use, and passed.
- **NOT VERIFIED**: something checked failed. Say what, first.
- **INCONCLUSIVE**: the checks that matter could not run here. Say what would settle it.

```
Verdict: VERIFIED
Verified:
- <command>: <result, e.g. "212 passed, 0 failed">
- <manual check>: <what you did and what you saw>
Not verified:
- <what could not run here and why, e.g. "e2e suite needs a Postgres service">
Baseline (if a claim was "better"):
- <measurement>: before <x>, after <y>, spread <z>
```

Never write "all tests pass" without having run them in this session. If something failed and you could not fix it, say so first, not last.
