---
name: help
description: Explain what daddy-claude can do, in plain words with example prompts. Lists every skill grouped by purpose, explains one skill, agent or hook in detail, or suggests which skills fit a described goal. Use for "help", "what can you do", "what does gear-4th do", "which skill should I use for X", "how do I use daddy-claude", or when someone is new to the toolkit.
---

# Help

This skill answers questions about the toolkit itself. It reads the installed skills, so anything added later shows up too.

## Commands

```bash
python3 <this-skill-dir>/scripts/explain.py                  # everything, grouped, one line each
python3 <this-skill-dir>/scripts/explain.py gear-4th         # one skill, agent or hook, with example prompts
python3 <this-skill-dir>/scripts/explain.py --ask "my tests are slow"   # which skills fit, in order
```

## How to answer

1. **"What can you do?"** Run the overview. Show the groups with one line per skill, then name the three to try first: `daddy` (routes any request), `grill-me` (asks questions before a big build) and `luffy` (learns the project and keeps code clean).
2. **"What does X do?"** Run `explain.py X` and add, in a few sentences: when to use it, what it produces, and what it will not do. Give two example prompts. If X is a gear, compare it with the gear above and below (the table in `skills/daddy/SKILL.md`).
3. **"Which skill for Y?"** Run `explain.py --ask "Y"`, then explain the suggested order in one line per skill. If nothing fits, say so and offer `daddy`, which can search for an outside tool.
4. **"How do I start?"** Point to `docs/GUIDE.md` in the repository and walk through its first steps.

Keep answers short and concrete. Use the exact skill names so the person can say them back. Do not run the skills while explaining them; offer to run one at the end.

## Example prompts

`references/examples.md` has two or three prompts for every skill and agent. When a new skill is added, add its section there; `explain.py --check` and the test suite fail without it.
