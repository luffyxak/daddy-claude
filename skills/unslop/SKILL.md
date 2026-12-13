---
name: unslop
description: Rewrite prose so it reads like a person wrote it, keeping every fact. A scanner flags 18 numbered patterns (AI vocabulary, inflated verbs, not-X-but-Y, dashes as punctuation, chatbot phrases, filler, vague sources, title case, bold labels that repeat the line, long sentences) and the skill covers the ones only judgment catches. Use for READMEs, docs, PR descriptions, commit messages, release notes, posts and replies, or when asked to "unslop", "humanize", "make it not sound like AI" or "tighten this writing".
---

# Unslop

Prose slop is text that costs the reader attention and gives nothing back. Readers learned to spot it, and once they do they stop trusting the rest. This skill removes it and keeps every fact, number, command and link.

For code (narrating comments, dead code, placeholder names, swallowed errors) use the `deslop` skill. This one is for words.

## 1. Scan

```bash
python3 <this-skill-dir>/scripts/unslop.py README.md docs/
python3 <this-skill-dir>/scripts/unslop.py --stdin < draft.md
python3 <this-skill-dir>/scripts/unslop.py --fix CHANGELOG.md   # safe fixes only: quotes, "in order to", "utilize"
```

The scanner skips fenced code, inline code and link targets. It exits 1 while a warn-level finding remains, so it can gate CI.

## 2. Fix each finding by hand

Rule ids are stable so other skills and reviews can cite them.

<!-- unslop: off -->
| Id | Pattern | Fix |
|---|---|---|
| U01 | AI vocabulary: delve, crucial, pivotal, showcase, testament, underscore, foster, vibrant, tapestry, realm, robust, seamless, meticulous, holistic, transformative | The plain word, or say what it does. "Robust" becomes "retries three times, then queues the job". | <!-- slop: ignore -->
| U02 | "serves as", "stands as", "boasts" | "is", "has". |
| U03 | "not just X, but Y" and "not only... but also" | State the point once. |
| U04 | Em dashes, en dashes, or a spaced hyphen used as a dash | A period or a comma. Two sentences are usually clearer than one with a dash. |
| U05 | Chatbot phrases: "I hope this helps", "Let me know if", "Feel free to", "Great question" | Delete. |
| U06 | Filler: "in order to", "it is important to note that", "due to the fact that", "when it comes to" | "to", delete, "because", delete. | <!-- slop: ignore -->
| U07 | Vague sources: "experts say", "studies show" | Name the source and link it, or delete the claim. |
| U08 | A trailing "-ing" phrase that adds no fact (", highlighting its importance") | Delete it, or make it a sentence with a fact in it. |
| U09 | Abstract nouns used as metaphors: landscape, journey, paradigm, north star, ecosystem, cornerstone | The concrete thing: "the three payment providers", not "the payments landscape". |
| U10 | utilize, leverage, facilitate, commence | use, use, help, start. |
| U11 | Curly quotes | Straight quotes. `--fix` does this. |
| U12 | Generic closers: "In conclusion", "Overall,", "The future looks bright" | End on the last real fact, the next step or the link. | <!-- slop: ignore -->
| U13 | Praise or agreement openers: "Great question", "You're right" | Start with the answer. |
| U14 | Stacked hedges: "could potentially", "might possibly" | One hedge. Usually "may". Often none. |
| U15 | Emoji in headings | Remove. Headings name content. |
| U16 | Title Case Headings | Sentence case headings. |
| U17 | A bold label the line repeats: "**Speed:** Speed improved" | Drop the label, or make the label add something. |
| U18 | A sentence over 38 words | Split it. One idea per sentence. |
<!-- unslop: on -->

## 3. Then the judgment pass

No regex catches these. Read the text once more for each:

- **J1 Forced threes.** Lists of exactly three adjectives or clauses, used for rhythm. Keep the ones that are real items; cut the padding.
- **J2 One name per thing.** If it is "the profile" in one paragraph, it is not "the project map" in the next. Pick one name and repeat it.
- **J3 Numbers over adverbs.** "Much faster" becomes "from 900 ms to 120 ms". If there is no number, the adverb was a guess; cut it.
- **J4 Name the actor.** "The config is written" becomes "The CLI writes the config", unless the actor is unknown or does not matter.
- **J5 Mechanism over mood.** Cut any sentence that could appear unchanged in another project's docs. Say what this thing does and how.
- **J6 No figurative verbs.** Code does not "breathe", "shine" or "come alive". Say what it does.
- **J7 Whole sentences.** Keep articles and verbs. Spell out arrows, ampersands and abbreviations the reader may not know.
- **J8 Answer first.** The first sentence carries the point. Background comes after, if at all.

## 4. Check you kept the meaning

Diff the before and after. Every fact, number, command, link and caveat in the original must still be there, or be gone on purpose with a reason you can state. Shorter is common but not the goal. Clear is the goal.

## Gate it

To keep docs clean, add the scanner to CI on the files people read:

```yaml
- run: python3 path/to/unslop.py README.md docs/ --min-level warn
```

Silence a line that must keep a flagged word (a quote, a product name) with `<!-- unslop: ignore -->` at the end of the line.
