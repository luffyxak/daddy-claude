---
name: sharpen
description: Turn a request into a deeper version of itself before any work starts, by asking what a top professional in the field would do that the request leaves out, what raw material they would start from, which methods and tools they would use, and what outside check would prove the result right. Returns a rewritten prompt for the user to approve and does not do the task. Use for "sharpen this", "make this prompt better", "what am I missing", or before a large task with a thin description.
---

# Sharpen

Most requests describe the first idea of the work, not the best version of it. Sharpen asks for a deeper version, not a bigger one, and hands back a prompt that asks for exactly that.

## Steps

Answer these four from the request, the repo and what you know of the field:

1. **What would a top professional do here that the request does not ask for?** A senior payments engineer asked to "add Stripe" would also handle webhooks idempotently, reconcile against Stripe's records, and test with their CLI's event fixtures.
2. **What raw material would they start from** instead of a summary? The provider's API reference rather than a blog post, production logs rather than a bug description, the real dataset rather than a sample.
3. **Which methods and tools would they use?** Name them: property-based tests, a load test with a target, a profiler, a threat model, a usability test with five users.
4. **What outside check would show the result is right**, other than the agent or the user saying so? A passing contract test against the sandbox, a benchmark number, a screenshot diff, a third-party validator.

Then rewrite the request so it asks for exactly that. In the rewrite:

- Keep the user's goal and constraints word for word where they were specific.
- Ask the agent to settle any choice an experiment can settle by prototyping it, and to recommend an option based on what it observed.
- Leave choices that depend on taste or business priorities to the user, and list them as open questions.
- Name the done check.

## Output

1. The four answers, one or two lines each.
2. The rewritten prompt in a code block, ready to send.
3. Open questions only the user can answer.

Do not start the task. The user decides whether to send the sharpened prompt. If the request is already sharp, say so and change nothing.
