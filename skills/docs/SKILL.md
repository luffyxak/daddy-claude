---
name: docs
description: Write or fix documentation people actually use - READMEs, setup guides, API references, architecture notes, ADRs, changelogs and code comments - grounded in the real code and verified by running every command. Use when asked to write or update a README, document a module or API, explain the architecture, write an ADR or changelog, or when docs are out of date.
---

# Docs

Documentation is only useful if it is correct and findable. Wrong docs are worse than none, because people trust them.

## Ground rules

- **Read the code first.** Every claim in the docs comes from the code, config or a command you ran, not from a guess about how such projects usually work.
- **Run every command you document**, in a clean state where possible. If you could not run one, mark it.
- **Write for one reader.** A new contributor, an API consumer and an operator need different documents. Decide which one this is.
- **Say what it is in the first sentence.** Then how to use it. History and philosophy come last, if at all.
- **Prefer examples to descriptions.** A working snippet beats a paragraph.
- **Plain language.** Run the `deslop` prose checks before finishing: no marketing words, no unmeasured claims.

## README

In this order, skipping what does not apply:

1. Name and one sentence on what it does and for whom.
2. A short example of it in use (code, command or screenshot).
3. Install / quick start: the fewest steps to a working result, copy-pasteable.
4. Usage: the main tasks, each with an example.
5. Configuration: options with defaults.
6. Development: how to run tests, lint and build (pull from the project profile).
7. Project status, license, how to contribute.

## API reference

For each public function, endpoint or command: what it does, parameters with types and defaults, return value or response, errors, and one example. Generate from docstrings or schemas when the project has tooling for it, rather than duplicating by hand.

## Architecture notes

One page: the main components and what each owns, how a request or job flows through them, where state lives, the external dependencies, and the few rules that keep it healthy ("handlers never touch the database directly"). A diagram in Mermaid or ASCII if it helps. Link to the code for each component.

## Architecture decision records

`docs/adr/NNNN-title.md`: Context (the forces at play), Decision (what we chose), Consequences (what gets easier and harder), Status. One decision per record. Never edit an accepted ADR's decision; supersede it with a new one.

## Changelogs

Follow the existing format (often Keep a Changelog). Group by Added, Changed, Deprecated, Removed, Fixed, Security. Write entries for users of the software, not for its developers: "Exports now include archived projects", not "Refactor export query".

## Code comments

Comment the why: constraints, workarounds with links, non-obvious invariants, performance reasons. Do not comment the what, and do not narrate changes. Docstrings follow the project's existing style (Google, NumPy, JSDoc, rustdoc).

## Keeping docs alive

When code changes, grep the docs for the names you changed. Put docs next to the code they describe so they show up in the same diff.

## Done

A reader in the intended role can follow the document start to finish without asking a question, and every command in it works.
