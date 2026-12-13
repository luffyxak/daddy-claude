# Luffy rules in detail

Each rule: what it asks, why, a bad and a good example, and how it is checked. Examples use Python and TypeScript; the idea carries to any language.

## L1. Match the house, not your habits

**Why.** A reviewer reads style drift as carelessness, and mixed styles make every later diff noisier.

**Bad.** The project uses two-space indent, single quotes and no semicolons. The new file uses four spaces, double quotes and semicolons because that is the model's default.

**Good.** Run the formatter the project already configures. Where none exists, copy the measured conventions in `.luffy/profile.md` and the file next door.

**Check.** The format and lint commands in the profile pass with no changes to files you did not touch.

## L2. Put code where its neighbors live

**Why.** Architecture decays one convenient import at a time.

**Bad.** A React component calls `fetch` directly when every other component goes through `src/api/client.ts`. A Django view runs raw SQL when the rest use model managers.

**Good.** Follow the dependency direction written in Judgment. New code goes in the folder where the analog lives.

**Check.** Every new import points the same way existing imports in that layer do.

## L3. Reuse before writing

**Why.** Duplicate helpers drift apart and then disagree in production.

**Bad.** Adding `formatCurrency()` to a new `utils/format.ts` when `src/lib/money.ts` already exports `formatMoney()`.

**Good.** `rg -i "format.*(money|currency|price)"` before writing; import the existing one.

**Check.** No new function whose body duplicates an existing one.

## L4. Smallest diff that fully solves the task

**Why.** Every extra changed line costs review time and hides the real change.

**Bad.** Fixing a null check and, while there, renaming three variables, reordering imports and converting the file to a different async style.

**Good.** The null check, the test that proves it, nothing else. Note other problems you saw in the report instead of fixing them silently.

**Check.** Each hunk in `git diff` traces back to the task.

## L5. Names say what a thing is or does

**Bad.** `data2`, `result_new`, `handleClick2`, `processDataFinal`, `helpers_v2.py`, `ImprovedUserService`.

**Good.** `unpaidInvoices`, `retryDelayMs`, `parse_iso_week`, `UserService` (changed in place).

**Check.** slop S030, S031, F002.

## L6. Comments explain why, never narrate

**Why.** Narration describes the edit, which is noise the moment it is merged. Restating comments go stale and lie.

**Bad.**
```python
# Added caching to improve performance
# This function returns the user
def get_user(user_id):
```

**Good.**
```python
# Cached because the auth middleware calls this on every request.
def get_user(user_id):
```
Or no comment at all when the code is clear. Match the comment density the profile measured for the language.

**Check.** slop S020, S021, S022.

## L7. Nothing dead or fake

**Bad.** `console.log("here")`, `# old_impl()` blocks, `raise NotImplementedError` in a feature that was supposed to be finished, or a file edit that contains `// ... rest of the code unchanged`.

**Good.** Complete code. If something is truly out of scope, leave it untouched and say so in the report.

**Check.** slop S001 to S012, S060.

## L8. Errors handled the house way

**Bad.**
```ts
try { await save(order) } catch {}
```
```python
except Exception:
    pass
```

**Good.** Use the project's error types and logger, and let errors propagate the way neighboring code does. Catch only what you can handle, and handle it.

**Check.** slop S040 to S045.

## L9. No new dependency without a reason

**Why.** Each dependency is code you now own: security updates, license, bundle size, install time.

**Bad.** Adding `lodash` to use `debounce` once in a codebase that already has a `debounce` helper, or adding `requests` to a project built on `httpx`.

**Good.** Use what the stack has. If a new package is warranted, add it with the project's package manager so the lockfile updates, and name it with the reason in the report.

**Check.** Diff of manifests and lockfiles.

## L10. Tests in the house style

**Bad.** A pytest-style test file in a project that uses `unittest` classes; a `__tests__/` folder in a project that keeps `*.test.ts` beside the source; a bug fix with no test.

**Good.** Copy the nearest test file's structure, fixtures and naming. For a bug fix, write the test first and watch it fail on the old code.

**Check.** The profile's test command, and the new test fails when the fix is reverted.

## L11. Prove it

**Why.** The most expensive slop is a confident "done" on code that does not run.

**Good.** Run the commands from the profile that apply, read the output, fix what broke, rerun. Report the commands and results. If something cannot run in this environment, say so explicitly.

**Check.** The report lists commands and outcomes.

## L12. Leave no stray files

**Bad.** `IMPLEMENTATION_SUMMARY.md`, `test_quick.py`, `app.py.bak`, `server_old.js` left in the working tree.

**Good.** The summary goes in the reply or PR description. Scratch work goes in a temp directory and is deleted.

**Check.** slop F001, F002; `git status` shows only intended files.

## L13. Keep public surfaces stable

**Why.** Callers you cannot see (other repos, clients, stored data) break silently.

**Good.** If the task truly requires a change to a signature, route, flag, config key or schema, find every caller with search, update them, add a migration where data is involved, and list the change in the report.

**Check.** Search results for every changed public name.

## L14. Never weaken the safety net

**Bad.** Marking a failing test `skip`, adding `# type: ignore` to silence a real error, raising a lint threshold, committing with `--no-verify`, putting an API key in source.

**Good.** Fix the cause. If a check is wrong, say so and ask before changing it.

**Check.** slop S044, S050, S051; any diff to test, lint or CI config gets a stated reason.
