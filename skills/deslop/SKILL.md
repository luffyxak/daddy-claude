---
name: deslop
description: Remove the tells of machine-written code and prose - narrating comments, dead code, placeholder names, swallowed errors, marketing words, filler, inflated claims and formulaic structure - without changing behavior or meaning. Use when asked to "remove AI slop", "make this not sound like AI", "clean up generated code", humanize docs or READMEs, or tidy a diff before review.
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

Applies to READMEs, docs, PR descriptions, commit messages and user-facing copy.

| Slop | Fix |
|---|---|
| Marketing words: seamless, robust, powerful, cutting-edge, blazing fast, revolutionary, unleash | Say what it does. "Handles 10k requests/s on one core" instead of "blazing fast". | <!-- slop: ignore -->
| Claims without measurement: "100x better", "the ultimate" | Remove, or replace with the measured number and how it was measured. | <!-- slop: ignore -->
| Openers that announce instead of say: "In today's fast-paced world", "Let's dive in", "It's worth noting that" | Delete the opener; start with the point. | <!-- slop: ignore -->
| Not-X-but-Y contrasts and rule-of-three lists used for rhythm | Write the plain statement. Use a list only when there are really that many items. |
| Every paragraph ending in a one-line moral | Cut the moral. |
| Bold labels on every bullet, emoji section headers | Plain bullets. Headings that name the content. |
| Hedging stacks: "may potentially help to possibly improve" | One verb, one claim. |
| Passive voice that hides who acts | Name the actor: "The CLI writes the config", not "The config is written". |
| Em-dashes everywhere | Commas, periods or parentheses. |

Keep every fact, number, command and link. Keep the author's voice where it is clearly theirs. Shorter is usually better but not the goal; clarity is.

## Done

- The scanner reports nothing above info level on the cleaned lines, or each remaining line is marked intentional.
- Tests pass and behavior is unchanged.
- Prose says the same things in fewer, plainer words.
