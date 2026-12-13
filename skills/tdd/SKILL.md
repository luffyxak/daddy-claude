---
name: tdd
description: Build or fix behavior test-first - write a failing test that states the requirement, make it pass with the simplest code, then clean up with the test as a safety net. Also covers what makes tests worth keeping. Use when asked for TDD, test-first, red-green-refactor, when fixing a bug, when adding logic with tricky edge cases, or when asked to add or improve tests.
---

# TDD

A test written before the code is a specification you can run. A test written after often just describes whatever the code happens to do.

## The cycle

1. **Red.** Write one test for the next small piece of behavior. Run it and watch it fail for the right reason: an assertion about the missing behavior, not an import error or a typo. If it passes already, either the behavior exists or the test is wrong.
2. **Green.** Write the simplest code that makes it pass. Resist building ahead of the tests.
3. **Refactor.** Clean up names, duplication and structure in both code and tests while everything stays green. Run the tests after each change.

Repeat with the next behavior. Keep each loop to minutes, not hours.

For a bug fix, the first red test reproduces the bug. It is the proof the fix works and the guard against it coming back.

## Choosing the next test

Start with the simplest case that forces real code, then grow:

1. The happy path with the simplest input.
2. Variations that change the output.
3. Boundaries: zero, one, many, empty, maximum, exactly at a limit.
4. Invalid input and error paths.
5. Interactions: concurrency, ordering, retries, idempotency, where they matter.

## Tests worth keeping

- **Test behavior, not implementation.** Assert on outputs and observable effects. A test that breaks when you rename a private function is a maintenance cost.
- **One reason to fail.** A test named `test_refund_rejects_amount_above_original` fails for one reason and tells you which.
- **Arrange, act, assert**, visibly separated. Hide irrelevant setup in fixtures or builders; keep relevant setup in the test.
- **Real over mocked.** Mock at the edges you do not control (network, clock, payment provider), not your own modules. Over-mocked tests pass while the system is broken.
- **Deterministic.** Control time, randomness and ordering. A flaky test teaches everyone to ignore red.
- **Fast enough to run constantly.** Slow tests go to a separate suite.

Match the project's testing style: framework, file location, naming, fixtures. The `luffy` skill's profile records these.

## When the code is hard to test

That is design feedback. Usually the logic is tangled with I/O. Pull the decision-making into a pure function that takes inputs and returns outputs, test it directly, and keep a thin layer that does the I/O.

## Done

- Every new behavior has a test that failed before the code existed.
- The full suite passes.
- Deleting or breaking the core line of the change makes at least one test fail.
