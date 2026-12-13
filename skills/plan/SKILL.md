---
name: plan
description: Turn a short request into a product spec and a build plan whose every step ends at a check someone can run. Ambitious about what to build, light on how, so later steps can adapt. Use when asked to plan, scope, spec, break down or design a feature, app or change before building it, or when a request is one or two sentences but the work is more than an afternoon.
---

# Plan

A one-line request leaves most of the decisions unmade. A plan makes them visible while they are still cheap to change, and gives the builder a definition of done for each step.

Two failure modes to avoid:

- **Under-scoping.** Building exactly the literal request and missing what any user of the thing would expect.
- **Over-specifying.** Fixing low-level implementation details up front. If the plan guesses wrong, the error flows into everything built on it. Decide the *what* and the *checks*; let the builder choose the *how* with the code in front of them.

## Steps

### 1. Ground it

If the work happens inside an existing codebase, profile it first (the `luffy` skill) and read the parts the change touches. A plan that ignores the existing architecture is fiction.

Ask the owner only questions whose answers change the plan: who uses this, what must it never do, what is the deadline or budget, what already exists. Ask a few at once, not one at a time. When you can make a reasonable default instead, make it and write it down as an assumption.

### 2. Write the spec

Save it as `docs/plans/<slug>.md` (or wherever the project keeps design docs) with these sections:

```markdown
# <Feature or product name>

## Goal
Two or three sentences: who it is for and what they can do afterwards that they cannot do now.

## Users and core flows
The 3 to 7 journeys that matter, each as a sentence a user would say.

## Scope
Features grouped by priority: must, should, later. Be generous with "should":
that is where a good product separates from a demo.

## Out of scope
What a reader might expect but this work will not do.

## Constraints and assumptions
Stack, platforms, data, performance or compliance limits. Every default you chose without asking.

## Design direction
For anything with a UI: the feel, density, typography and color intent in a few lines.
For APIs and libraries: the shape of the public surface.

## Risks
What could make this fail or take twice as long, and how the plan hedges.
```

### 3. Write the build plan

Break the scope into steps a single focused session can finish. Each step:

```markdown
### Step N: <outcome, not activity>
Delivers: <what exists afterwards>
Depends on: <step numbers or "nothing">
Done when:
- [ ] <behavior a test, command or person can check>
- [ ] <...>
```

Rules for steps:

- Name the outcome ("Users can reset a password by email"), not the activity ("Work on auth").
- Each "Done when" line must be checkable by someone other than the builder: a test that passes, a command's output, a page that shows X after doing Y. "Code is clean" is not a check.
- Order by dependency, then by risk: do the part most likely to change the plan first.
- Keep the first step small enough to finish quickly. It proves the toolchain and the plan.
- Include the work people forget: migrations, error states, empty states, loading states, docs, configuration, and the test setup itself.

### 4. Review it before handing it over

Read the plan as the skeptical engineer who has to build it:

- Can each step be verified without trusting the builder's word?
- Is anything in "must" actually a "later"? Is anything obvious missing from "must"?
- Did you specify implementation details that the builder should decide? Remove them.
- Would the owner recognise their request in the Goal?

Then present a short summary: the goal, the must-haves, the number of steps, the assumptions that most need confirming.

## Handing off

For a long autonomous build, pass the plan to the `marathon` skill. For a single feature, build step by step and run the checks after each step (the `verify` skill).
