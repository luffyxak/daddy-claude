# Guide: your first session with Daddy Claude

This walks through installing the toolkit and using it on a real project, one step at a time. It assumes you use Claude Code; the same skills work in other tools that read Agent Skills.

## 1. Install

```text
/plugin marketplace add luffyxak/daddy-claude
/plugin install daddy-claude@daddy-claude
```

Restart Claude Code. You need Python 3.10 or newer for the scripts; nothing else.

## 2. Ask what it can do

```text
help
```

You get every skill grouped by purpose, one line each. To learn about one:

```text
help: what does gear-3rd do?
```

You do not have to remember skill names. Describe what you want and the `daddy` router picks the skills. Naming a skill directly also works.

## 3. Let it learn your project

Open Claude Code in your project and say:

```text
use luffy to learn this project
```

Luffy writes `.luffy/profile.md`: the stack, the real test and lint commands, where code lives, the naming and formatting the project uses, and what CI checks. Every later change follows it. The file stays out of your commits unless you choose to share it.

## 4. Starting something new? Get grilled first

For a new project or a vague idea:

```text
grill me: I want an app where my running club can log runs and see a weekly leaderboard
```

`grill-me` asks one question at a time (who uses it, what must be in the first version, what data it keeps, where it runs) and offers a default for each, so "just decide" is always a fine answer. The answers go to `.luffy/brief.md`, and every later step reads them.

## 5. Pick a gear

Gears set how careful the work is. `daddy` picks one for you; you can name it:

| Say | When |
|---|---|
| `gear 2nd: ...` | one small change you want proven and clean |
| `gear 3rd: ...` | a change that crosses modules or touches login, payments or personal data |
| `gear 4th: ...` | a feature too big for one sitting |
| `gear 5th: ...` | a whole app or release, from idea to deploy-ready |

Higher gears ask you more questions at the start and check more before saying done. None of them deploys, publishes or spends money without your yes.

## 6. Everyday asks

| You want | Say |
|---|---|
| A bug fixed | "Checkout fails for some users with a 500. Find out why." |
| Tests | "What tests does this project need? Write and run them." |
| To know if a change is safe | "Is it safe to merge this?" |
| Red CI fixed | "CI is red on my PR. Fix it." |
| To understand code | "How does a request get from the router to the database?" |
| Faster code | "The dashboard takes 4 seconds to load. Make it faster." |
| A production check | "Is this ready for production?" |
| Cleaner writing | "Unslop the README." |
| A grind until done | "Loop until every test in tests/api passes, max 15 turns." |
| A recap | "What did I get done this week?" |

## 7. Make it better at your project

At the end of a long session:

```text
reflect
```

It saves what this session taught it (the real test command, a flaky test, a correction you made) to `.luffy/lessons.md`, which loads at the start of every session. If the same mistake keeps coming back, ask for `correct`: it turns the mistake into a lint rule, a type or a test, so it fails instead of being repeated.

To check how easy your repo is for an agent to work in:

```text
how agent friendly is this repo?
```

## 8. Turn things off

| Variable | Effect |
|---|---|
| `DADDY_SLOP=off` | no slop check after edits |
| `DADDY_GUARD=off` | no guard on destructive shell commands |
| `DADDY_LOOP=off` | no loop stop hook |
| `DADDY_AUTOREFRESH=off` | the profile is not refreshed at session start |

## Where things live in your project

| Path | What |
|---|---|
| `.luffy/profile.md` | what Luffy measured about the project |
| `.luffy/brief.md` | the answers from grill-me |
| `.luffy/lessons.md` | what earlier sessions learned |
| `.luffy/loop.md` | an active loop's prompt and progress |
| `.marathon/` | spec, progress, contracts, reviews and decisions for long builds |
| `docs/testing/test-plan.md` | the test plan, kept with the code |
| `docs/release.md` | the release checklist with rollback |
