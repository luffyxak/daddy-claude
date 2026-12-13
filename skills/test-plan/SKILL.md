---
name: test-plan
description: Work out every kind of test a specific project needs, write the plan to docs/testing/test-plan.md, then build the missing tests and run the whole plan with results recorded. Picks layers from what the project is (web app, API, CLI, mobile, data, library) and prefers tools the project already uses. Use when asked for a test plan, test strategy, "what should we test", "test everything", better coverage, or before a release.
---

# Test plan

A good test plan is specific to one project: a CLI needs golden output tests and no browser, a web app needs end-to-end journeys and accessibility checks, an API needs authorization tables and contract tests. This skill decides which apply, writes them down, then does the work.

## 1. Draft the layers

```bash
python3 <this skill>/scripts/plan_tests.py .          # preview
python3 <this skill>/scripts/plan_tests.py . --write  # save docs/testing/test-plan.md
```

The script reads the project through the `luffy` profile and lists each test layer with a priority (must, should, could), the reason it applies, a tool, and whether the project already has it. It prefers tools already in the project over new ones. Treat its output as a draft: delete layers that do not fit and add ones it could not see (for example payment webhooks, a queue consumer, a scheduled job).

If the project keeps its tests docs elsewhere, put the plan there instead and say where.

## 2. Rank scenarios by risk

Fill the **Risk-ranked scenarios** table. For each, ask what would hurt users or the business most if it broke:

- Money moves, data is lost or leaked, someone sees another user's data.
- The main journey fails: sign up, sign in, the core action, checkout, export.
- Edge cases the code handles today by accident: empty input, huge input, unicode, time zones, concurrent edits, retries.
- Every bug fixed in the last few months (`git log --grep fix`): each deserves a regression test.

Ten sharp scenarios beat a hundred shallow ones. Map each to the cheapest layer that can catch it.

## 3. Build what is missing

Work down the table, `must` first:

- Follow the project's existing test style exactly (the `luffy` profile lists naming, location and runner). New test infrastructure (a runner, Playwright, test containers) is a new dependency: say why it is needed and ask before adding it.
- Write each test to fail first against a broken version (comment out the line, flip the condition), then restore. A test that cannot fail proves nothing.
- No sleeps for timing; wait for the condition. No tests that depend on order or on the network unless they are marked and skipped by default.
- Keep fixtures small and readable. Build data in the test, not in a 2,000-line shared fixture file.

## 4. Run the whole plan

Run every layer that can run here, from cheapest to most expensive, and fill the **Results** section:

| Layer | Command | Result | Notes |
|---|---|---|---|

Record failures honestly, with the first error line. Layers that cannot run here (no browser, no database, no device) are listed as **not run** with what they need, never as passed. If CI should run a layer that it does not, add it to the workflow or say exactly which step to add.

## 5. Hand off

Finish with: what the plan covers, what was added, the result of the run, and the top gaps left in priority order. Keep the plan file current; it is the next session's starting point, and the `daddy` gears reuse it.
