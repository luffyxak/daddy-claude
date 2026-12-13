---
name: loop
description: Repeat one task prompt across turns until a verifiable finish line is met, with a required iteration cap (default 20) and a done promise the agent may only write once the work is checked. Uses the plugin's Stop hook and a state file in .luffy/loop.md, so each turn picks up from the files and git history the last one left. Use for "keep going until the tests pass", "loop until done", grinding through a migration or a long checklist, or when work stalls one turn short of finished.
---

# Loop

Some work finishes in one turn. Some needs ten: a test suite to get green, a migration across fifty files, a checklist that each pass shortens. A loop feeds the same prompt back after every turn until the finish line is met or the cap is reached.

## When to loop, and when not

Loop when the finish line is a command that prints pass or fail and progress is saved in files between turns. Do not loop on taste ("make it nicer"), on work that needs a person's answer, or on anything that spends money or touches production.

## 1. Write the prompt

The same prompt runs every turn, so it must say how to find where things stand:

```text
Make every test in tests/api pass.
Each turn: run `npm test -- tests/api`, pick the first failing test, fix its cause, rerun.
Log what you did in .luffy/loop-log.md (one line per turn).
Never skip, delete or weaken a test.
Done when `npm test -- tests/api` exits 0 twice in a row.
```

## 2. Start it

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/hooks/loop.py" start "<prompt>" --max 20 --promise "ALL API TESTS PASS"
```

- `--max` caps the turns: 1 to 100, default 20. Pick the smallest number that could work.
- `--promise` is the exact text that ends the loop. The agent ends a reply with `<promise>ALL API TESTS PASS</promise>` only after the done check passes.

Outside the plugin, run the same script from wherever it is installed.

## 3. While it runs

Each time the agent tries to stop, the hook checks the last reply for the promise. Without it, the hook sends the prompt back with the iteration number. Writing the promise to get out of a loop that is not done is the one thing that breaks this skill: if the work is stuck, say so and let the cap end it.

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/hooks/loop.py" status   # iteration and promise
python3 "${CLAUDE_PLUGIN_ROOT}/hooks/loop.py" stop     # end it now
```

`DADDY_LOOP=off` disables the hook for a session.

## 4. After it ends

The final state moves to `.luffy/loop-done.md` with the reason it ended. Run the done check once more yourself, then report: iterations used, how it ended, the done check's output, and the commits made. If it hit the cap, report what is still failing and the most likely reason it did not converge.
