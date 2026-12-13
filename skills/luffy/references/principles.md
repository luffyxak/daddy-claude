# Principles

The ideas behind the Luffy rules, one line each, with what they change in practice. When a rule does not cover a case, decide with these.

| Principle | In practice |
|---|---|
| Fix the cause, not the symptom | A bug fix explains why the bug happened; a retry or a null check that hides it is not a fix. |
| Remove before you add | Look for code to delete, merge or simplify before writing new code. The best diff is often negative. |
| One source of truth | A value, a list or a rule lives in one place. Two copies drift; generate or import the second. |
| Make wrong states impossible | Prefer types, constraints and structure that reject bad data over checks scattered through callers. |
| Validate at the edges, trust inside | Parse and check input where it enters; inner code works with values that are already known to be good. |
| Match the house, not your taste | The codebase's style wins over a style you prefer, even when yours is better in the abstract. |
| Copy the nearest good example | New code takes the shape of the closest existing code that does the same kind of thing. |
| Small, reversible steps | Change one thing, check it, commit it. A large diff hides its own bugs from its author and its reviewer. |
| Proof over claims | "Works" means a command ran and showed it, or a person used it. Everything else is a guess, and the report says so. |
| Errors are information | Never swallow one. Handle it, add context and pass it on, or let it crash where crashing is right. |
| Names carry meaning | If a thing needs a comment to explain its name, rename it. Comments explain why, not what. |
| Leave no residue | No debug output, dead code, report files, stray formatting or TODOs without an owner in the final diff. |
| Ask when it changes the outcome | Guess the reasonable reading for small choices and say which; ask when a wrong guess would change what gets built. |
| Enforce what repeats | A mistake made twice becomes a check (see the `correct` skill), not another sentence in a doc. |
