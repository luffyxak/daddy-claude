---
name: refactor
description: Change the structure of code without changing its behavior, in small verified steps with tests as the safety net, and know when to stop. Use when asked to refactor, clean up, simplify, restructure, untangle, extract, rename across a codebase, reduce duplication, or pay down tech debt.
---

# Refactor

A refactor is only safe if behavior is unchanged, and you only know behavior is unchanged if something checks it after every step.

## Before touching anything

1. **State the goal in one sentence.** "Make adding a new payment provider a one-file change." "Remove the circular import between orders and billing." Without a goal, refactoring has no end.
2. **Pin the behavior.** Run the tests that cover the code. If coverage is thin, write characterization tests first: tests that record what the code does now, including its odd edge cases. They are not a judgment of correctness; they are a tripwire.
3. **Commit or stash** a clean starting point.

## Work in small steps

Each step is one named, mechanical transformation, followed by the tests:

- Rename (variable, function, module) using the language server or a project-wide search, including strings, docs and config that reference it.
- Extract function, extract module, inline function, inline variable.
- Move code to the layer or module where it belongs.
- Replace a conditional chain with a lookup table or polymorphism.
- Introduce a parameter object for a long argument list.
- Delete dead code. Confirm with search that nothing references it, including dynamic references (reflection, string dispatch, routes, templates).

Run the tests after every step. If they fail, undo the step rather than debugging forward. Commit after each green step with a message that names the transformation.

Never mix a refactor with a behavior change in the same commit. If you find a bug, write it down, finish or stash the refactor, and fix the bug separately with its own test.

## Know when to stop

- The goal sentence is true.
- The next change would be a matter of taste rather than a clear improvement.
- You are about to change a public interface that the task did not ask you to change.

## Simplification checklist

When the goal is "simplify", look for:

- Abstractions with one implementation and no second one coming.
- Wrapper functions that only pass arguments through.
- Configuration options nobody sets.
- Defensive checks for states the types or callers already rule out.
- Duplicate logic that should share one function, and shared functions that grew flags to serve unrelated callers (split them).

Fewer lines is a side effect, not the target. The target is code a newcomer understands faster.

## Report

The goal, the transformations applied (one line each), what you deliberately left alone, and the test results before and after.
