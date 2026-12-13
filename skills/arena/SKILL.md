---
name: arena
description: Get several independent attempts at the same task in parallel, grade them against a rubric written before they start, pick the best as a base, and fold in the strongest parts of the others. Use for design decisions that are hard to undo, a first version of something with no precedent, naming or API shapes, prompts and copy, or when one attempt would lock in the wrong shape. Triggers include "arena", "try a few ways", "compare approaches", "best of N".
---

# Arena

One attempt at a hard design tends to commit to its first idea. Several independent attempts show the range of good answers, and the comparison shows which parts are actually better.

## 1. Frame

Every candidate gets the same brief, so the brief is the contract.

1. **The artifact**: exactly what each candidate produces (a module sketch with types, a schema, an API spec, a page, a prompt).
2. **The rubric**: three to six criteria you can grade, specific to this task. For an API: number of concepts a caller must learn, how invalid states are prevented, how it evolves. Write it before seeing any candidate. Candidates do not see it.
3. **The field**: three candidates is the default. Use more when there are clearly different directions to explore.
4. **Separate outputs**: each candidate writes to its own folder (`/tmp/arena/<task>/candidate-<n>/`) or its own git worktree. Shared files make the results meaningless.

## 2. Run in parallel

Start all candidates in one message as separate agents. Each gets the task, the shared context files to read, its own output path, and a request to finish with a short rationale: the options it considered and why it rejected them. If one produces nothing, continue with the rest and note it.

## 3. Grade

Read every candidate end to end before choosing. Score each against the rubric one criterion at a time, not on overall feel. For a second opinion, have the `critic` agent score them blind (labels only) and compare. Disagreement means the rubric was unclear or one of you is biased; read both rationales before deciding.

Pick as the base the one a future maintainer could extend most easily without breaking it. On a tie, take the smaller interface.

## 4. Graft

Walk each losing candidate once more for what is worth taking, usually one or two parts each. Rewrite each part into the base by hand so the result has one consistent design. Never paste sections together.

- If the candidates converged on one shape, that agreement is strong evidence. Ship it.
- If they diverged wildly, the brief was underspecified. Tighten it and run again rather than averaging.

## 5. Verify

Check the merged result like any other work, with `verify`. If verification finds a problem, either the brief was wrong (reframe and rerun) or a candidate had the answer and the graft missed it (go back to step 4).

## Output

The merged artifact, plus a short note: the base and why, each graft and where it came from, what was rejected, any convergence or dropouts, and the verification result.

Arena costs several times a single attempt. Use it for decisions that are expensive to reverse, not for routine edits.
