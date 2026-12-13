---
name: explain
description: Explain how a piece of code works, why it is built that way, or both, so a person actually understands it. "How" traces the runtime flow and where things live; "why" reads the commit history, PRs and issues behind a decision and keeps their uncertainty; "teach" combines both into a plain explanation that builds up step by step. Use for "how does X work", "why is it like this", "where should this code go", "teach me this", "walk me through", or before changing code you do not understand.
---

# Explain

Understanding comes before changing. This skill answers three different questions, and it matters which one was asked.

| Question | Mode | Source of truth |
|---|---|---|
| How does it work? Where should new code go? | **how** | The code, run or traced |
| Why is it built this way? Where did this number come from? | **why** | The history: commits, PRs, issues, docs |
| Help me really understand it | **teach** | Both, explained plainly |

## How

1. State your reading of the scope in one line if the question is broad. The user can redirect.
2. Find the entry points (routes, commands, jobs, exported functions) and trace one real request or call end to end. Note each hop as `file:line`.
3. Name the main pieces, what each owns, and how data moves between them. Draw a small diagram for three or more parts.
4. For "where should this go", name the layer that owns the concern, the nearest existing example to copy, and what would be wrong with the other candidate places.

Read the code; do not guess from file names. Run it when tracing by reading is ambiguous.

## Why

1. Find the commits that introduced the target and changed it: `git log -L` on the function, `git log -S` on a constant, `git blame` on the lines.
2. Read the PR descriptions and review threads behind those commits (`gh pr view <n> --comments`), linked issues and design docs.
3. Quote what the authors said. Mark your own inferences as inferences. Say plainly what the record does not answer.

## Teach

1. Decide the few things the person should understand, from why they are asking (about to change it, reviewing it, new to it) and what they already know.
2. Run **how** and **why** as needed, then start with a plain definition: what the thing is in general terms, then what it does here.
3. Build the picture in steps. For three or more moving parts, draw a short series of diagrams where each adds one part, rather than one diagram with everything.
4. Give the smallest complete answer first, then stop and let the person ask for more. No quizzes, no "the key insight is" framing.

Write in plain sentences, with the `unslop` rules. Lead with the answer.
