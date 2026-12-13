---
name: ui-critic
description: Judge and improve a user interface the way a strict design lead would - open it in a real browser, grade it on design quality, originality, craft and function with hard pass marks, then drive fix rounds until it passes. Use when building or polishing a web UI, landing page, dashboard or app screen, when asked "make it look better", "does this look good", "review the design", or when generated UI looks generic.
---

# UI critic

Models asked to judge their own interface tend to approve it. This skill separates the builder from the judge and gives the judge concrete criteria and a pass mark, so "looks fine" stops being the default answer.

## 1. Look at the real thing

Never grade a UI from its source code. Run it and open it:

- Start the dev server (the `run` command from the project profile, or the framework default).
- Open it in a browser tool if one is available (Playwright, a browser MCP, Chrome automation). Take screenshots at a phone width (390px) and a desktop width (1440px).
- Click through the main flow: every button, form and navigation item on the path a user would take. Note anything broken, slow or confusing.
- Check the browser console for errors.

If no browser is available, say so and grade only what you can verify. Do not invent visual judgments.

## 2. Grade on four criteria

Score each from 1 to 10 with specific evidence (what on the screen earned or lost the points).

| Criterion | Question | Pass |
|---|---|---|
| **Design quality** | Do color, type, spacing and layout form one coherent identity with a clear visual hierarchy? Is it obvious where to look first? | 7 |
| **Originality** | Are there deliberate choices specific to this product, or is it a stock template: centered hero, purple gradient, three feature cards, generic icons, placeholder copy? | 6 |
| **Craft** | Consistent spacing scale, aligned edges, readable contrast (WCAG AA), type scale, hover/focus/empty/loading/error states, nothing overflowing at either width. | 7 |
| **Function** | Can a first-time user complete the main task without help? Do all controls work? Are labels clear? Keyboard reachable? | 8 |

Any criterion below its pass mark fails the round, regardless of the average. Design quality and originality carry the most weight, because they are what separates a product from a template.

Signs of generic generated UI to call out by name: gradient text on headings, glassmorphism everywhere, emoji as icons, every section the same card grid, lorem ipsum or "Lorem-like" marketing copy, buttons that do nothing.

## 3. Write the critique

Save it to `.daddy/ui-review-<round>.md`:

- Scores with one line of evidence each.
- The three changes that would raise the scores most, as specific instructions ("Increase body text to 16px and line height to 1.6; the 13px grey text fails contrast at 3.1:1"), not adjectives ("make it cleaner").
- Bugs found while clicking through, with steps.

## 4. Iterate

Hand the critique to the builder (yourself in a new pass, or a builder agent). After fixes, judge again from fresh screenshots, not from memory of the last round. Stop when every criterion passes or after five rounds; if a criterion will not move, the direction itself may be wrong, so propose a different direction to the user rather than polishing.

For long builds, the `marathon` skill runs this as its evaluator step; `agents/evaluator.md` is a ready-made skeptical judge.

## Done

All four criteria at or above their pass marks on fresh screenshots at both widths, the main flow works end to end, and the console is clean.
