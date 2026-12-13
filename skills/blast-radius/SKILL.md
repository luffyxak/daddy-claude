---
name: blast-radius
description: Find what a change could break outside its own diff, and prove the one fact that makes it safe by running real code instead of arguing. Looks past grep at data formats, database columns, API responses, config keys, feature flags, background jobs and library internals. Use for "what could this break", "blast radius", "is this safe to merge", before merging a small diff you do not fully trust, or before changing shared code, schemas or public APIs.
---

# Blast radius

Listing the callers of a function takes seconds and is not the job. The job is the breakage a symbol search will not show: a JSON field a mobile app reads, a column a nightly report queries, a cache key another service shares, a default a library changed between versions.

## Evidence ladder

Rate every safety claim by how far down this ladder it got, and say where it stopped:

1. **Asserted.** You said it. Worth nothing alone.
2. **Pointed.** A real `file:line`, or the library's own source at the pinned version.
3. **Traced.** You walked the bad case step by step and showed it cannot reach the failure.
4. **Ran.** A script or test calls the real code and fails loudly if the claim is wrong.
5. **Reproduced.** You exercised it in the running app.

Most changes need one fact at level 4. Getting there is usually a ten-line script.

## Steps

1. **Read the whole change.** The diff, every symbol it adds, renames or deletes, and what now behaves differently even where the diff does not say so (a new default, a changed order, a dropped field).
2. **Find the one fact it is safe because of.** Most risky-looking changes are safe for a single reason, such as "this only removes cache entries that already expired". Name that fact. If it holds, most of the risk list clears at once. Spend your time here.
3. **Look where grep stops.**
   - Serialized shapes: API responses, events, queue messages, files on disk, anything another program or an older client reads.
   - Storage: columns, indexes, migrations, data already written in the old format.
   - Configuration: environment variables, feature flags, default values, build settings.
   - Time: startup and shutdown order, retries, scheduled jobs, async callbacks, cache lifetimes.
   - Dependencies: read the library source at the version in the lockfile, including local patches.
   - Other languages or repos that read the same bytes.
4. **Rate each risk honestly.** How likely, how bad, and how to check. Keep the ones you confirmed. List the ones you checked and cleared separately, with the reason. A search that finds nothing is a result; write down the search.
5. **Prove the safety fact.** Write the script or test that runs the real code, run it, and paste the output. If you cannot get it past level 3, write "unproven" next to it.
6. **For a wide change,** ask the `reviewer` agent the same question separately and merge the answers. Two independent passes catch different problems.

## Report

- **What changed**, including the part that is not obvious from the diff.
- **The safety fact**, its ladder level, and the proof (command and output), or "unproven".
- **Risks**: how each one breaks, `file:line`, likelihood, cost, and how to check it.
- **Cleared**: what you checked and why it is fine.
- **Before merging**: the cheapest test that would catch the real bug, ready to add.

Never invent a caller or an API. Cite real code. Strip secrets and private data before the report goes anywhere shared.
