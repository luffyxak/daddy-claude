---
name: daddy
description: Front door for daddy-claude: reads any request, picks the right skills, agents and gear, runs them in order, and when nothing installed fits, finds and vets a well-maintained outside skill, MCP server, library or repo and proposes it. Use at the start of any coding task when unsure which skill applies, when the user says "daddy", "do it all", "handle this end to end", "what should I use for", or asks for something no other skill covers.
---

# Daddy

One entry point for everything. The job here is routing and orchestration: decide what kind of work this is, how much rigor it deserves, which skills run in which order, and what is missing.

## 1. Read the request

Write down, for yourself, in three lines:

- **Goal**: the outcome the user wants, in their words.
- **Surface**: which part of which project it touches. If the project has no `.luffy/profile.md`, the first skill in any chain is `luffy`.
- **Risk**: what breaks, for whom, if this goes wrong. Production data, money, auth and public interfaces are high risk.

If the goal is ambiguous in a way that would change what you build, ask one question. If many answers are missing (a new product, a vague "build me an app"), switch to `grill-me`, which asks them one at a time and saves a brief. Otherwise pick the reasonable reading, say which, and go.

If the user is asking about the toolkit itself ("what does gear-4th do", "what can you do"), answer with `help` instead of running anything.

## 2. Pick the gear

The gear sets how much planning, testing and independent checking the work gets. If the user named a gear, use it. Otherwise:

| The work | Gear |
|---|---|
| A question, a one-line fix, a rename | none: answer or fix directly, then `verify` |
| One focused change in one area | [gear-2nd](../gear-2nd/SKILL.md) |
| A feature or fix that crosses modules, or anything touching auth, payments or data | [gear-3rd](../gear-3rd/SKILL.md) |
| A multi-step build that spans sessions | [gear-4th](../gear-4th/SKILL.md) |
| A product or release taken all the way to deploy-ready | [gear-5th](../gear-5th/SKILL.md) |

Tell the user the gear in one line ("Running this in Gear 3rd: it touches login and billing"). They can move it up or down.

## 3. Route to skills

Get a first suggestion from the router script, then use judgment:

```bash
python3 <skill-dir>/scripts/route.py "the user's request"
```

The full map of skills, agents and common chains is in [references/catalog.md](references/catalog.md). Typical chains:

- **Bug**: luffy, debug, verify, git-ship
- **Feature**: luffy, plan, tdd, verify, review, git-ship
- **"Is this ready for production?"**: luffy, test-plan, security, launch
- **"Make it faster"**: luffy, perf, verify
- **Unfamiliar repo**: luffy (profile and Judgment), then whatever the task needs
- **Vague idea for a new project**: grill-me, plan, then the gear that fits
- **"CI is red"**: ci-fix, verify
- **"Is it safe to merge?"**: blast-radius, challenge
- **"How does this work?" / "Why is it like this?"**: explain
- **"What did I do this week?"**: recall

Run each skill in the chain fully before the next. Skip a skill only when it clearly adds nothing, and say which you skipped.

## 4. When nothing installed fits, find it

Some asks need a capability this toolkit does not have: a framework-specific skill, an MCP server for a service, a library. Look in this order and stop at the first good answer:

1. **Already available**: skills and MCP tools in the current session, the project's own dependencies and scripts, the language's standard library.
2. **The project's ecosystem**: the official package for the service (an official SDK beats a community wrapper), tools the project's framework recommends.
3. **Outside search**: skill collections, MCP server registries, package registries and GitHub. Search with the concrete need ("MCP server for Linear issues"), not the vague one.

Vet every outside candidate before proposing it:

```bash
python3 <skill-dir>/scripts/vet_repo.py owner/repo
```

The script scores activity, adoption, license and maintenance from GitHub metadata and lists blockers (archived, no license). Then read the thing itself: the README, the SKILL.md or the entry point, and anything it runs on install. Check what it can access (network, files, credentials) against what it needs.

Propose the best one to three options to the user with: what it does, why it fits, its health score, license, and what it would be able to access. **Install or run outside code only after the user says yes.** Prefer pinning a version. Never pipe a download into a shell.

If nothing good exists, say so, and offer to build the missing piece as a project script or a new skill with `skill-forge`.

## 5. Close the loop

After the chain finishes:

- Report in the format the last skill uses (usually `verify`'s): what changed, what was verified, what was not.
- Record what this project taught you with `luffy`'s lessons script (step 5 of the luffy skill), or run `reflect` after a long session, so the next session starts with it.
- If the same mistake came up twice, offer `correct` to turn it into a check.
- If a gap in this toolkit made the work harder, note it for the user as a possible new skill.
