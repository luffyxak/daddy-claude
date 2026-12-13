---
name: grill-me
description: Interview the user before building, one focused question at a time, until the goal, users, scope, data, integrations, quality bar and delivery target are clear, then save the answers to .luffy/brief.md and adapt the plan to them. Questions are picked for the kind of project (web app, API, mobile, CLI, AI feature, empty folder). Use when the user says "grill me", "ask me questions", "interview me", "help me figure out what to build", when a request is vague or large, or before Gear 4th and 5th work.
---

# Grill me

A plan built on guesses fails late and expensively. Ten minutes of sharp questions up front decides what gets built, how it is tested and where it runs. This skill asks those questions, keeps the answers, and changes the work to fit them.

## 1. Look before you ask

Never ask what the repo can answer. Read `.luffy/profile.md` (run the `luffy` skill if it is missing), the README, and any existing `.luffy/brief.md`. Then list the questions that are still open:

```bash
python3 <this-skill-dir>/scripts/brief.py questions .        # the 8 that change the most decisions
python3 <this-skill-dir>/scripts/brief.py questions . --all  # every relevant question
```

The list is tailored: a web UI is asked about browsers and accessibility, an API about its callers, an AI feature about what it must never say, an empty folder about the stack. Drop any question the conversation already answered and record that answer instead.

## 2. Ask one question at a time

- One question per message. Lead with the question, then one line on why it matters.
- Offer two to four likely answers as short options when you can, plus "something else". People answer choices faster than blank prompts.
- Say the default you will use if they skip ("If you skip this, I'll assume email and password with one role").
- Follow up when an answer is vague. "Lots of users" becomes "about how many in the first month?" Stop after one follow-up; take what you get.
- Stop at the quick list unless the user wants more or the answers open new risk (health data, payments, a hard deadline). Then ask the questions that risk raises.

Record each answer as it comes, so nothing is lost if the session ends:

```bash
python3 <this-skill-dir>/scripts/brief.py record scope.must "booking, reminders, cancel"
python3 <this-skill-dir>/scripts/brief.py assume delivery.where   # the user skipped; keep the default
```

If the user says "just decide", record defaults with `assume` for the rest and move on. Assumptions are marked as such, so later skills know they are soft.

## 3. Play it back

When the questions are done, summarize the brief in five lines or fewer: the problem, the success check, day-one scope, the hard constraints, and the riskiest assumption. Ask "Is this right?" once. Fix what they correct.

## 4. Adapt the work to the answers

The brief is only useful if it changes what happens next. Map the answers to concrete changes and say which you made:

| Answer | Change |
|---|---|
| Success check | Becomes the done check in `plan` and the evaluator contract in `marathon` |
| Day-one scope and out-of-scope list | Sets milestone 1; everything else goes to a later milestone |
| Personal, financial or health data | `security` threat model gets data-protection items; `launch` adds backups and retention |
| Outside services | `test-plan` adds contract tests and failure cases for each |
| Auth and roles | Authorization tests for every role and every protected route |
| Browsers, devices, accessibility | The end-to-end and accessibility layers of `test-plan` |
| Deadline with real cost | Pick Gear 3rd over 4th; cut scope before cutting tests |
| Hosting and budget | `launch` picks the deploy target that fits |
| Must-never-happen list | Each item becomes a test or a check that fails the build |

Then hand off to the right next skill. For a new product that is usually `plan` or `gear-5th`; for a feature, `gear-3rd`.

## Rules

- Never ask for passwords, keys or tokens. If a service needs one, say where it will be read from (an environment variable) and move on.
- Keep personal details about the user out of the brief. It describes the project.
- The brief belongs to the user. They can edit `.luffy/brief.md` by hand; read it fresh each time.
