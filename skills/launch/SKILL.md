---
name: launch
description: Make a project production-ready and prepare its deploy - score readiness from evidence (secrets, config, lockfiles, container, health check, CI, tests, migrations), fix the gaps, add the missing deploy setup in the project's own style, and write a release checklist with a rollback plan. Never deploys without the user's yes. Use when asked to ship, deploy, go live, release, "make it production ready", containerize, or before the first deploy of a project.
---

# Launch

"Works on my machine" and "ready for production" differ by a known list: config from the environment, no secrets in git, reproducible builds, a container or platform config, a health check, CI that gates merges, a way back if the release goes wrong. This skill checks that list from evidence, closes the gaps, and stops before anything leaves the machine.

## 1. Score it

```bash
python3 <this skill>/scripts/ready.py .
```

The scorecard marks each check **pass**, **WARN** or **FAIL** with what it found. FAIL means something that leaks or breaks in production (a committed `.env`, debug mode on). Treat WARN as a gap until you know why it does not apply (a library needs no health check). Then run the two companions, since readiness includes both:

- `security` skill, step 0: dependency audit, secret scan and static analysis.
- `test-plan` skill: the plan's `must` layers pass, including a smoke test.

## 2. Close the gaps

Fix in this order, smallest change that works, in the project's own idiom (`luffy`):

1. **Secrets**: remove committed env files from git, add them to `.gitignore`, and tell the user which values to rotate. Removing a file from the latest commit does not remove it from history; say so.
2. **Config**: every setting that differs between environments comes from environment variables, with an `.env.example` listing each one and a safe default only where one exists. Fail fast at startup when a required variable is missing.
3. **Reproducible build**: commit the lockfile, pin the runtime version, make the build one command.
4. **Package**: if the project has no deploy target, propose the simplest one that fits ([references/deploy.md](references/deploy.md) has patterns per stack). A container should use a pinned slim base, a multi-stage build, a non-root user and a `.dockerignore`.
5. **Operate**: a `/health` (alive) and, where it has dependencies, `/ready` (can serve) route; structured logs to stdout; graceful shutdown on SIGTERM.
6. **Gate**: CI runs lint, tests and the build on every pull request.

Re-run `ready.py` until there are no FAILs and each remaining WARN has a stated reason.

## 3. Write the release checklist

Create `docs/release.md` (or the project's equivalent) with:

- **Pre-deploy**: scorecard result, test plan result, security baseline, migrations reviewed (each one reversible or backward compatible with the running version).
- **Deploy**: the exact commands or pipeline, and which environment first (staging before production when one exists).
- **Verify**: the smoke checks to run against the deployed URL and the metrics or logs to watch for the first 15 minutes.
- **Roll back**: the exact command to return to the previous version, and what to do about a migration that already ran.

## 4. Deploy only on the user's yes

Deploying, publishing a package, pushing an image to a registry, changing DNS or touching a cloud account reaches outside the machine and may cost money. Prepare everything, show the user the checklist and the command, and run it only when they say so. After a deploy, run the smoke checks and report what they returned.

## Report

```
Readiness: <verdict and counts, before -> after>
Fixed: <each gap closed>
Left: <each remaining WARN and why it is acceptable, or what it needs>
Release: <path to the checklist; deployed or waiting for the user's yes>
```
