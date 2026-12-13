---
name: gear-2nd
description: Gear 2nd, the focused mode - one change in one area done cleanly in a single sitting, with the project profiled, the nearest code copied in shape, a failing test first, the full verify ladder and a slop scan before calling it done. Use when the user says "gear 2nd" or "gear 2", or for a bug fix or small feature that stays inside one module.
---

# Gear 2nd: focused

The everyday gear. One agent, one sitting, one area of the code. Faster than the higher gears because it skips the written plan and the independent reviewers, but it does not skip proof.

## What runs

1. **Know the house** (`luffy` steps 1 and 2): `detect.py --check`, refresh if stale, read `.luffy/lessons.md`, find the nearest analog for what you are about to write.
2. **Pin the behavior** (`tdd` or `debug`): for a bug, reproduce it and write the test that fails now; for a feature, write the first test of the new behavior. Skip only for changes with no behavior (docs, config, a rename), and say so.
3. **Make the change**: the smallest diff that fully solves it (L4), in the analog's shape.
4. **Prove it** (`verify`): format, lint, typecheck, the targeted tests, the full suite where it runs in reasonable time, then exercise the behavior directly.
5. **Clean it** (`luffy` step 4): `slop.py` on the diff, fix every error, then read the diff against L1 to L14.
6. **Learn** (`luffy` step 5): record anything the next session should not rediscover.

## Shift up when

- The change spreads past one module or more than a handful of files.
- It touches authentication, authorization, payments, personal data or a public API.
- You find you need a plan to keep track of it.

Say "shifting to Gear 3rd" and why, then continue with [gear-3rd](../gear-3rd/SKILL.md).

## Done means

```
Gear: 2nd
Changed: <what and why>
Followed: <analog files>
Verified: <commands and results; the behavior exercised>
Not verified: <anything that could not run here, or "nothing">
```
