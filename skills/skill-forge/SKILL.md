---
name: skill-forge
description: Create, improve and validate Agent Skills (SKILL.md folders) - capture a repeatable workflow as a skill, write a description that triggers at the right moments, keep the body lean with details in references, add scripts for deterministic steps, and test it. Use when asked to make a skill, turn a workflow into a skill, improve or debug a skill that does not trigger, or check skills before publishing.
---

# Skill forge

A skill is a folder with a `SKILL.md` that teaches an agent one repeatable job. Agents read every skill's name and description up front and load the body only when the description matches the task, so the description decides whether the skill is ever used.

## 1. Decide if it should be a skill

Good candidates: a workflow you have explained more than twice, a process with steps that are easy to get wrong, team conventions an agent keeps missing, a task that benefits from a script. Poor candidates: one-off facts (put them in project docs), things the agent already does well.

## 2. Gather real examples

Before writing, collect two or three real instances of the task: the input, what a good result looked like, and the mistakes made along the way. Skills written from imagination describe the happy path and miss the parts that actually go wrong.

## 3. Lay out the folder

```
my-skill/
├── SKILL.md          # required: frontmatter + instructions
├── scripts/          # optional: code for deterministic or fiddly steps
├── references/       # optional: detail loaded only when needed
└── assets/           # optional: templates and files used in output
```

The folder name is the skill name: lowercase letters, digits and hyphens, up to 64 characters.

## 4. Write the frontmatter

```yaml
---
name: my-skill
description: <What it does> - <how, in a phrase>. Use when <the situations, phrasings and file types that should trigger it>.
---
```

The description (max 1024 characters) is the trigger. Make it:

- **Specific about when**: list the phrases a user would actually type and the situations where it applies.
- **Slightly pushy**: agents under-use skills, so name adjacent situations too ("also when...").
- **Free of instructions**: how to do the job belongs in the body.

## 5. Write the body

- Lead with the outcome and the steps, in order. Imperative voice.
- Explain why a step matters when skipping it is tempting. Agents follow reasons better than capitalized commands.
- Show formats with a short template or example rather than describing them.
- Keep `SKILL.md` under 500 lines. Move long tables, per-language details and edge cases into `references/` and say exactly when to read each file.
- Put anything that must be exact every time (parsing, validation, file generation) in a script and tell the agent to run it, not to reimplement it.
- End with a "Done" section: checkable conditions for finishing.

## 6. Test it

1. Run the validator: `python3 <this-skill-dir>/scripts/validate.py path/to/skills` (checks names, folder match, description length, frontmatter, line count and that relative links resolve).
2. Trigger test: write five prompts that should use the skill and three that should not. Check in a fresh session which ones load it. Adjust the description until the split is right.
3. Task test: run the real examples from step 2 with the skill and compare against the good results. Fix the instructions where the agent went wrong, then run again.

## 7. Improve over time

When an agent using the skill makes a mistake, add the lesson in one or two lines where it applies, with the reason. Remove lines that never change behavior. A skill that only grows becomes noise.

## Done

- `validate.py` passes with no errors.
- The description triggers on the should-prompts and not on the should-not prompts.
- A run on a real example produces a result as good as the best manual one.
