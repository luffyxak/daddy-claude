# Example prompts

Two or three things you can say to reach each skill and agent. `explain.py NAME` shows the ones for NAME. Each `## name` section must exist for every skill (a test checks this).

## daddy
- "daddy, add Stripe checkout to this app"
- "I don't know which skill I need. Here is the problem: ..."
- "Is there a good library for PDF parsing that fits this project?"

## help
- "help: what does gear-4th do?"
- "What skills does daddy-claude have?"
- "Which skill should I use to speed up my tests?"

## grill-me
- "grill me about this project before you start"
- "Ask me questions until you know what to build"
- "I have a rough idea for a habit tracker app. Interview me first."

## luffy
- "Learn this codebase and keep your changes in its style"
- "Profile this repo"
- "Check my last commit for AI slop"

## gear-2nd
- "gear 2nd: fix the off-by-one in pagination"
- "Small change, but prove it works: rename the config flag"

## gear-3rd
- "gear 3rd: add role-based access to the admin API"
- "Change how refunds are calculated, with a review and a PR"

## gear-4th
- "gear 4th: build the reporting module over a few sessions"
- "This feature is too big for one go. Plan it and keep going until it's done."

## gear-5th
- "gear 5th: build a booking app for my salon from scratch"
- "Go all out: take this idea to a deploy-ready release"

## plan
- "Plan the CSV import feature before writing code"
- "Write a spec for multi-tenant support"

## sharpen
- "Sharpen this prompt: add search to the docs site"
- "What am I missing in this request before you start?"

## tdd
- "Write the test first for the discount rules"
- "TDD the date parser"

## marathon
- "Run a long build of the mobile backend, with handoffs between sessions"
- "Keep building overnight from this spec"

## loop
- "Loop until every test in tests/api passes, max 15 turns"
- "Keep going on the lint errors until ruff is clean"

## arena
- "Try three different designs for the cache layer and pick the best"
- "Run an arena on the landing page hero"

## explain
- "How does a request get from the router to the database here?"
- "Why is the retry limit 7? Find where that came from."
- "Teach me how this auth flow works"

## recall
- "What did I get done this week?"
- "Where did we leave off on the billing refactor?"
- "What did we decide about soft deletes?"

## verify
- "Verify the export feature actually works"
- "Prove this fix before you call it done"

## debug
- "Checkout fails with a 500 for some users. Find out why."
- "This test is flaky. Debug it."

## review
- "Review my branch before I open a PR"
- "Review PR 42"

## challenge
- "Challenge this diff: try to break it"
- "Do an adversarial review of the payment changes"

## blast-radius
- "What could this change break?"
- "Is it safe to merge the session refactor? Show proof."

## security
- "Do a security review of this API"
- "Is our file upload safe?"

## perf
- "The dashboard takes 4 seconds to load. Make it faster."
- "Profile the import job and cut its memory use"

## test-plan
- "What tests does this project need? Write and run them."
- "Plan end-to-end, integration and load tests for the API"

## ci-fix
- "CI is red on my PR. Fix it."
- "Why did the build fail?"

## git-ship
- "Commit this in logical pieces and open a PR"
- "Write a PR description for my branch"

## launch
- "Is this ready for production?"
- "Set up deployment for this app and give me a release checklist"

## handoff
- "Write a handoff so the next session can continue"
- "Save progress, my context is nearly full"

## refactor
- "Refactor the order service without changing behavior"
- "Untangle this 900-line file"

## deslop
- "Remove AI slop from the code I just wrote"
- "Clean up the comments and names in this module"

## unslop
- "Unslop the README"
- "This release note sounds like AI. Fix it."

## docs
- "Update the README to match the code"
- "Write API docs for the public endpoints"

## ui-critic
- "This page looks generic. Make it look designed."
- "Review the dashboard UI in a real browser"

## reflect
- "Reflect: what should we remember from this session?"
- "Save what we learned about this repo"

## correct
- "Agents keep importing the DB client directly. Stop that for good."
- "Turn our repeated review comments into checks"

## agent-ready
- "How agent-friendly is this repo?"
- "Set this repo up so Claude can work in it without asking"

## skill-forge
- "Make a skill for our release process"
- "Check my SKILL.md for problems"

## planner
- "Used by plan, marathon and gears 4th and 5th to turn a short ask into a spec."

## evaluator
- "Used by marathon and gears 4th and 5th to run the app and grade it against the contract."

## reviewer
- "Used by review, challenge and blast-radius to read a diff it did not write."

## security-auditor
- "Used by security to verify one suspected vulnerability at a time."

## critic
- "Used by gears 3rd to 5th and arena to attack findings and drop the weak ones."
