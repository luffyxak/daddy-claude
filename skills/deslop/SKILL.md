---
name: deslop
description: Remove the tells of machine-written code and prose: narrating comments, dead code, placeholder names, swallowed errors, marketing words, filler, inflated claims and formulaic structure, without changing behavior or meaning. Use when asked to "remove AI slop", "make this not sound like AI", "clean up generated code", humanize docs or READMEs, or tidy a diff before review.
---

# Deslop

Slop is anything a careful human author would not have written: text that takes up the reader's attention without giving anything back. It is easy to produce and expensive to read.

## Code

Run the scanner from the `luffy` skill on the change or the files:

```bash
python3 <luffy-skill-dir>/scripts/slop.py --base main      # a branch
python3 <luffy-skill-dir>/scripts/slop.py path/to/file.py  # whole files
```

Then fix by hand, because only you can judge intent:

| Slop | Fix |
|---|---|
| Comments that narrate the edit ("Added X", "Now we...") | Delete. Put history in the commit message. |
| Comments that restate the code ("This function returns the user") | Delete, or replace with the *why* if there is a non-obvious one. |
| Commented-out code | Delete. Git remembers it. |
| Debug prints and `debugger` statements | Delete, or use the project's logger at the right level if the output is actually useful. |
| Placeholder or versioned names (`data2`, `temp`, `handleStuff`, `_new`, `V2`) | Rename for what the thing is. Merge copies back into the original. |
| Empty `catch` or `except: pass` | Handle the error, let it propagate, or log it with context the way the codebase does. |
| `any`, `@ts-ignore`, `# type: ignore` added to silence errors | Fix the types. If a suppression is truly needed, add the reason on the same line. |
| Over-defensive checks for impossible states | Delete when the types or callers guarantee the state. |
| Wrapper functions and abstractions with one caller and no reason | Inline. |
| Report files (`SUMMARY.md`, `CHANGES_MADE.md`) | Delete. The summary belongs in the PR or the reply. |

Run the project's tests after cleaning. Deslopping must not change behavior.

## Prose

Comments and docstrings are part of the code pass above. For READMEs, docs, PR descriptions, commit messages and user-facing copy, use the `unslop` skill: it has its own scanner (`unslop.py`) with rules for AI vocabulary, dashes, chatbot phrases, filler, title-case headings and bold labels, and a set of judgment rules for what a scanner cannot see.

## Done

- The scanner reports nothing above info level on the cleaned lines, or each remaining line is marked intentional.
- Tests pass and behavior is unchanged.
- Any prose in the change passes `unslop`.
