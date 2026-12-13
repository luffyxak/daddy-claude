---
name: challenge
description: Adversarial review where reviewers try to break a change or design, and a finding only counts if a command proves it (a failing test, a repro script, real output). Unproven worries, style notes and hypothetical risks are dropped, so what remains is worth acting on. Use for "challenge this", "stress test", "tear this apart", "find blind spots", "prove me wrong", before merging risky work, or after the normal review passed and you still have doubts.
---

# Challenge

A normal review lists concerns. A challenge keeps only the concerns someone proved. It trades breadth for trust: every finding in the report comes with the command that shows it.

## 1. Frame

- **Scope.** What the user names. Otherwise the branch diff against its merge base, plus uncommitted changes.
- **Intent.** Restate in two sentences what the change is supposed to do, from the request, the commits and the PR description. A finding is a gap between this intent and real behavior. If the intent is unclear, ask before starting.

## 2. Send the adversaries

Start three `reviewer` agents in parallel, each with a different angle. Give each the scope, the intent and this brief:

> Break this change. Prove every finding by running something against the real code: a failing test, a repro script, a request and its response. Keep repro files in a scratch folder, not in the source tree. For each finding give a title, the exact command, the output it printed, and the output the intent requires. Leave out anything you did not run: style, naming, structure, and risks that need some future change to matter. Reporting no findings is a valid result.

Angles:

1. **Inputs**: empty, huge, malformed, unicode, concurrent, repeated, out of order.
2. **State and time**: existing data in old formats, partial failures, retries, restarts, clock and timezone edges.
3. **Trust**: a caller without permission, a hostile payload, a leaked error, a missing check on one path that exists on another.

For a design or plan rather than code, ask them to probe it with a prototype or by running the parts that already exist.

## 3. Verify

Rerun each finding's command yourself. Keep it only if the output shows the failure and the failure breaks the intent. Merge findings that share a root cause. Drop the rest and count them per adversary with the reason (could not reproduce, not a real break of intent, duplicate).

## 4. Report

- **Intent**: the restatement.
- **Findings**: for each, the command, its output, how it breaks the intent, and which angle found it. Or "no verified findings".
- **Dropped**: counts per adversary and why.

Do not fix anything in this skill. Hand the findings to `debug` or back to the author, each with its repro as the first regression test.
