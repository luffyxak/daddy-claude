---
name: recall
description: Recover context before working, either from the project's own history (what you got done in a time window, grouped by day and area, plus unmerged branches, the handoff note and saved lessons) or from earlier decisions on a topic (commits, PRs, issues and notes that mention it). Use for "what did I do this week", "recap yesterday", "standup notes", "where did we leave off", "what did we decide about X", or when picking up work after a break.
---

# Recall

Work that starts from a wrong memory of where things stand wastes the first hour. Recall rebuilds the picture from records, not from what the conversation remembers.

## What did I get done?

```bash
python3 <this-skill-dir>/scripts/recap.py                      # your commits, last 7 days
python3 <this-skill-dir>/scripts/recap.py --since yesterday
python3 <this-skill-dir>/scripts/recap.py --since 2026-12-01 --until 2026-12-08 --all-authors
```

It groups commits by day and by area, lists branches with unmerged work, and points at the handoff note and `.luffy/lessons.md` when they exist. Commits are only part of the story, so also check where the tools are connected:

- `gh pr list --author @me --state all --search "updated:>=YYYY-MM-DD"` for PRs opened, reviewed and merged.
- `gh issue list --assignee @me --state all` for issues closed.
- `git stash list` and `git status` for work that never got committed.

Write the result as outcomes, not commit subjects: "Shipped password reset (3 PRs), fixed the flaky checkout test, started the billing refactor (branch `billing-split`, not merged)." For a standup, add one line for what is next and one for what is blocked.

## Where did we leave off?

Read, in this order: the handoff note (`.marathon/handoff.md`, `.daddy/handoff.md`), the loop state (`.luffy/loop.md`), the brief (`.luffy/brief.md`), the last 20 commits, open branches, and `git status`. Check the handoff note against git; the code wins when they disagree. Then say in three lines what was done, what is half done, and the next step.

## What did we decide about X?

1. Search the history: `git log --all -S "<term>"`, `git log --all --grep "<term>" -i`, `gh pr list --search "<term>" --state all`, `gh issue list --search "<term>" --state all`.
2. Search the project's notes: `.luffy/lessons.md`, `.marathon/decisions.tsv`, AGENTS.md, CLAUDE.md, `docs/`.
3. Quote the decision and where it came from (commit, PR or file with a link). Mark anything you infer. Say what the record does not answer.

Recall reads; it changes nothing. To turn what you found into saved lessons, use `reflect`.
