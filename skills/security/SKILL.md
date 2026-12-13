---
name: security
description: Defensive security review of code you are authorized to assess - map the system and its trust boundaries, hunt for vulnerabilities by focus area, verify each candidate separately from finding it, rate severity from preconditions, then patch with a regression test and a search for variants. Use when asked for a security review, audit, threat model, vulnerability scan, "is this safe", or before shipping code that handles auth, payments, user input, files or secrets.
---

# Security

For defensive work on code the user owns or is authorized to assess. If the target is someone else's system and authorization is unclear, ask before going further. Report vulnerabilities in third-party projects privately to the maintainers, never as a public issue or pull request.

The pipeline separates **finding** from **verifying** on purpose. Finding should be generous: list anything suspicious. Verifying should be adversarial: kill anything that is not real. Asking one pass to do both quietly drops true bugs.

## 0. Run the automated baseline

```bash
python3 <this skill>/scripts/checks.py .        # which checks fit this project, which tools are installed
python3 <this skill>/scripts/checks.py . --run  # run them plus a built-in scan for committed secrets
```

The plan is chosen from the files present: dependency audits per lockfile, gitleaks for secrets, Semgrep and the language's own analyzer, and config scanners for Dockerfiles, Terraform and GitHub Actions. It installs nothing. If a useful scanner is missing, name it and its install command and ask before installing. Copy the table into `SECURITY-REVIEW/report.md` and treat every finding as a candidate for step 3, not as a confirmed bug. Scanners find the shallow half; the manual steps below find the rest.

## 1. Map the system

Write `SECURITY-REVIEW/threat-model.md` (add the folder to `.git/info/exclude`; findings about unpatched issues should not land in a public commit):

- **Assets**: what an attacker wants (data, money, accounts, compute, availability).
- **Entry points**: every place untrusted input arrives: HTTP routes, webhooks, queues, file uploads, CLI args, environment, third-party APIs, deserialized data.
- **Trust boundaries**: where data crosses from less to more trusted (browser to server, tenant to tenant, user to admin, app to database or shell).
- **Existing defenses**: auth middleware, ORM parameterization, CSRF tokens, sandboxing, rate limits.
- **Focus areas**: split the code into 3 to 8 slices, each with the vulnerability classes most likely there. Parallel reviewers given the whole codebase all find the same shallow bugs; reviewers given distinct slices find different ones.

## 2. Hunt, one focus area at a time

For each area, trace untrusted input from entry point to every sink. Check the classes that fit the code:

| Class | Look for |
|---|---|
| Injection | SQL built with string formatting, shell commands with user input, template rendering of user strings, LDAP/XPath/NoSQL queries, `eval` |
| Access control | missing authorization on a route, object IDs taken from the request without an ownership check (IDOR), admin functions reachable by users, tenant isolation gaps |
| Authentication | weak session handling, token comparisons that are not constant-time, password reset flows, JWT `alg` confusion, missing MFA checks |
| Input handling | path traversal in file paths, unbounded sizes, regex backtracking, XML external entities, unsafe deserialization (`pickle`, YAML `load`, Java serialization) |
| Server-side requests | user-controlled URLs fetched by the server (SSRF), redirects to arbitrary hosts |
| Secrets and crypto | keys in code or logs, homemade crypto, ECB mode, MD5/SHA1 for passwords, predictable randomness for tokens |
| Web | XSS through `innerHTML`/`dangerouslySetInnerHTML`/`v-html`, missing CSRF protection, permissive CORS, cookies without `HttpOnly`/`Secure`/`SameSite` |
| Memory safety (C, C++, unsafe Rust) | bounds, lifetimes, integer overflow in sizes, format strings, use after free |
| Dependencies | known-vulnerable versions: run the ecosystem's audit (`npm audit`, `pip-audit`, `cargo audit`, `govulncheck`) |

Record every candidate in `SECURITY-REVIEW/candidates.md` with file, line, the input path and why it might be exploitable. Do not filter yet.

## 3. Verify each candidate separately

Take each candidate fresh, ideally in a separate agent that sees only the candidate and the code (`agents/security-auditor.md`), and try to prove it:

- Is the input actually attacker-controlled on a reachable path?
- Does an existing defense stop it? Check the middleware, the ORM, the framework's escaping.
- Can you demonstrate it? Prefer an executable witness: a failing test, a curl request against a local instance, a crashing input under a sanitizer. A demonstrated bug is worth ten argued ones.

Mark each candidate **confirmed**, **likely** (argued but not demonstrated) or **rejected** with the reason.

## 4. Rate severity from preconditions

Rate by what an attacker needs, not by the category name:

- **High**: no preconditions, unauthenticated, remote.
- **Medium**: needs an account, user interaction, or one or two other conditions.
- **Low**: needs three or more conditions, local access, or an already-privileged position.

If a CVSS score is required, write the vector string and compute the score with a calculator library or tool. Do not do the arithmetic in your head.

Then challenge every High: "what would make this not exploitable?" Downgrade when the answer holds. Keep a person in the loop for anything rated High.

## 5. Patch

For each confirmed finding:

1. Turn the proof into a regression test that fails on the current code.
2. Fix the cause with the framework's own defense where one exists (parameterized queries, the auth decorator, the escaping helper), not a hand-rolled filter.
3. Run the test (now passes) and the suite.
4. Hunt for variants: search the codebase for the same pattern (`rg` for the dangerous call, the same missing check on sibling routes). Fix or list each one.
5. Where the pattern is syntactic, suggest a lint or Semgrep rule so CI catches the next one.

## 6. Report

Write `SECURITY-REVIEW/report.md`: the baseline table from step 0, a summary table (finding, severity, status, location), then one section per confirmed or likely finding with the input path, proof, impact, fix and test. List rejected candidates briefly so the next reviewer does not redo them. Do not include working exploit payloads for unpatched issues in anything that will be shared outside the team.
