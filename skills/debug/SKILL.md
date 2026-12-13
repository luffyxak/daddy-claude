---
name: debug
description: Find the real cause of a bug before changing code, using reproduction, evidence and narrowing instead of guess-and-patch. Use for any bug, failing test, crash, flaky behavior, wrong output, performance regression or "it worked yesterday", and whenever a first fix attempt did not work.
---

# Debug

The expensive way to debug is to guess a cause, patch it, see it still fail, and guess again. Each wrong patch adds noise. The cheap way is to make the failure happen on demand, then narrow down where it starts.

Do not change production code until step 4.

## 1. Reproduce

- Get the exact failure: full error, stack trace, failing input, environment, versions. Read the whole message; the answer is often in the part people skip.
- Make it happen on demand with the smallest command possible: one test, one curl, one script.
- If it does not reproduce, that is information: list what differs between where it fails and where you are (data, config, versions, timing, concurrency, OS).
- Flaky? Run it in a loop (`for i in $(seq 50); do <cmd> || break; done`) to get a failure rate, then look for shared state, ordering, time, randomness and network.

## 2. Gather evidence

- What changed? `git log -p --since=<when it worked> -- <suspect paths>`. If there is a known good commit, `git bisect run <repro command>` finds the culprit mechanically.
- Trace the data: log or print the values at each boundary the input crosses, from where it enters to where it goes wrong. The bug lives between the last correct value and the first wrong one.
- Check the assumptions you are most sure of. The config file you think is loaded, the branch you think is deployed, the function you think is called.

## 3. Form one hypothesis and test it

Write it down in one sentence: "The cache returns stale entries because the key ignores the tenant id." Then design a test that would fail if the hypothesis is wrong. Run it. If it fails, discard the hypothesis completely and return to the evidence; do not patch around it.

After three discarded hypotheses, step back: re-read the original error, question the reproduction, and look at the problem from the other end (from the output backwards instead of the input forwards).

## 4. Fix the cause

- Write a test that reproduces the bug and fails. Keep it; it is the regression guard.
- Fix the root cause, not the symptom. A `null` check where the value should never be `null` hides the real bug.
- Search for the same mistake elsewhere: `rg` for the pattern you just fixed. Bugs come in families.
- Remove every temporary print and log line you added in step 2.

## 5. Confirm

Run the new test (passes), the suite (still passes), and the original reproduction (fixed). Use the `verify` skill for the full ladder.

## Report

```
Cause: <one or two sentences, with the file and line>
Evidence: <how you know, e.g. the bisect result, the trace, the failing test>
Fix: <what changed and why it addresses the cause>
Also fixed: <same pattern elsewhere, or "searched, none found">
Verified: <commands and results>
```
