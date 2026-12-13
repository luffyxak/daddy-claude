---
name: handoff
description: Write a handoff note so a fresh session, a teammate or your future self can continue the work without re-reading the conversation - state, decisions, dead ends, exact next step. Use when the context is filling up, before a break, before compacting or clearing, when switching tasks, when asked to "write a handoff", "save progress", "summarize where we are", or when resuming work from an earlier note.
---

# Handoff

A conversation's context is temporary; the repository is not. Long work survives resets only if the state lives in files.

## When to write one

- The context window is getting full, or the session is about to be compacted or cleared.
- You are stopping with work unfinished.
- Another agent or person is taking over.
- A long task reaches a milestone (cheap insurance).

## Where

`.daddy/handoff.md` in the project root, or `.marathon/handoff.md` when a marathon run is active. Keep the folder out of version control unless the team wants it shared: add it to `.git/info/exclude`.

## What goes in it

```markdown
# Handoff: <task in one line>
Updated: <date and time>  Branch: <branch>  Last commit: <short sha and subject>

## Goal
What done looks like, in the user's terms. Link the spec or issue.

## State
- Done: <finished pieces, each with how it was verified>
- In progress: <the piece being worked on and exactly how far it got>
- Not started: <remaining pieces>

## Decisions
- <decision> because <reason>. (Things a newcomer might otherwise undo.)

## Dead ends
- Tried <approach>: failed because <evidence>. (Saves the next session from repeating it.)

## Open questions
- <question> - who can answer, or what would settle it.

## Next step
One concrete action: the file, the function, the command. Not "continue working".

## How to verify
The commands that prove the work so far is good.
```

Write facts, not narrative. Include file paths, command lines and error messages verbatim where they matter. Leave out the story of how you got here unless it explains a decision.

## Resuming from a handoff

1. Read the note fully.
2. Check it against reality: `git status`, `git log`, run the verification commands. Notes go stale; the code is the truth.
3. If the note and the code disagree, trust the code and update the note.
4. Start with the next step it names.

## Done

Someone with no access to this conversation could read the note and take the next step within five minutes.
