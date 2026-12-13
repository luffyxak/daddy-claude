#!/usr/bin/env python3
"""Build and run a security check plan for one project.

Usage:
    checks.py [ROOT]              # list the checks that fit this project and which tools are installed
    checks.py [ROOT] --run        # run the installed ones and the built-in secret scan, then summarize
    checks.py [ROOT] --json       # the plan (or, with --run, the results) as JSON

Checks cover dependency audits, committed secrets, static analysis and infrastructure files,
chosen from the files present. Nothing is installed; missing tools are listed with the
command that would install them so the user can decide. Standard library only.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "dist", "build", "target", "vendor", "__pycache__", ".next"}
MAX_FILE_BYTES = 1_000_000

# Built-in secret patterns: a fallback when gitleaks is not installed, not a replacement.
SECRET_PATTERNS = [
    ("AWS access key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,}\b")),
    ("Slack token", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}\b")),
    ("Stripe live key", re.compile(r"\bsk_live_[A-Za-z0-9]{20,}\b")),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("Private key", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----")),
    ("Anthropic or OpenAI key", re.compile(r"\bsk-(?:ant-)?[A-Za-z0-9_-]{32,}\b")),
    (
        "Password assignment",
        re.compile(r"(?i)\b(?:password|passwd|secret|api_key|apikey)\s*[:=]\s*['\"][^'\"\s]{8,}['\"]"),
    ),
]
PLACEHOLDER = re.compile(r"(?i)example|placeholder|changeme|dummy|your[_-]|xxx|<|\$\{|test")


@dataclass
class Check:
    kind: str  # dependencies, secrets, static analysis, infrastructure
    name: str
    command: list[str]
    install: str
    available: bool = False
    result: str = ""  # pass, findings, error, not run
    output: str = field(default="", repr=False)


def has(root: Path, *names: str) -> bool:
    return any((root / name).exists() for name in names)


def has_glob(root: Path, pattern: str) -> bool:
    return any(path for path in root.rglob(pattern) if not SKIP_DIRS.intersection(path.parts))


def plan(root: Path) -> list[Check]:
    checks: list[Check] = []

    def add(kind: str, name: str, command: list[str], install: str) -> None:
        checks.append(Check(kind, name, command, install, shutil.which(command[0]) is not None))

    if has(root, "package-lock.json"):
        add("dependencies", "npm audit", ["npm", "audit", "--audit-level=high"], "comes with Node.js")
    if has(root, "pnpm-lock.yaml"):
        add("dependencies", "pnpm audit", ["pnpm", "audit", "--audit-level", "high"], "comes with pnpm")
    if has(root, "yarn.lock"):
        add("dependencies", "yarn audit", ["yarn", "npm", "audit"], "comes with Yarn 2+")
    if has(root, "pyproject.toml", "requirements.txt", "uv.lock", "poetry.lock", "Pipfile.lock"):
        add("dependencies", "pip-audit", ["pip-audit"], "pipx install pip-audit")
        add(
            "static analysis",
            "bandit",
            ["bandit", "-r", ".", "-q", "-x", "./.venv,./tests,./node_modules"],
            "pipx install bandit",
        )
    if has(root, "go.mod"):
        add(
            "dependencies",
            "govulncheck",
            ["govulncheck", "./..."],
            "go install golang.org/x/vuln/cmd/govulncheck@latest",
        )
        add(
            "static analysis",
            "gosec",
            ["gosec", "-quiet", "./..."],
            "go install github.com/securego/gosec/v2/cmd/gosec@latest",
        )
    if has(root, "Cargo.lock"):
        add("dependencies", "cargo audit", ["cargo", "audit"], "cargo install cargo-audit")
    if has(root, "Gemfile.lock"):
        add("dependencies", "bundler-audit", ["bundle-audit", "check", "--update"], "gem install bundler-audit")
        add("static analysis", "brakeman", ["brakeman", "-q", "--no-pager"], "gem install brakeman")
    if has(root, "composer.lock"):
        add("dependencies", "composer audit", ["composer", "audit"], "comes with Composer 2.4+")

    add("secrets", "gitleaks", ["gitleaks", "detect", "--no-banner", "--redact"], "see github.com/gitleaks/gitleaks")
    add(
        "static analysis",
        "semgrep",
        ["semgrep", "scan", "--config", "auto", "--error", "--quiet"],
        "pipx install semgrep",
    )

    if has_glob(root, "Dockerfile*") or has_glob(root, "*.tf") or has(root, "k8s", "helm", "charts"):
        add("infrastructure", "trivy config", ["trivy", "config", "--exit-code", "1", "."], "see trivy.dev")
    if has_glob(root, "Dockerfile*"):
        add(
            "infrastructure",
            "hadolint",
            ["hadolint", *map(str, sorted(root.rglob("Dockerfile*"))[:5])],
            "see github.com/hadolint/hadolint",
        )
    if (root / ".github" / "workflows").is_dir():
        add("infrastructure", "zizmor (GitHub Actions)", ["zizmor", ".github/workflows"], "pipx install zizmor")
    return checks


def scan_secrets(root: Path) -> list[str]:
    """Look for likely committed secrets in tracked files (or all files outside a git repo)."""
    try:
        listed = subprocess.run(["git", "ls-files", "-z"], cwd=root, capture_output=True, check=True)
        files = [root / name for name in listed.stdout.decode().split("\0") if name]
    except (OSError, subprocess.CalledProcessError):
        files = [p for p in root.rglob("*") if p.is_file() and not SKIP_DIRS.intersection(p.parts)]
    hits = []
    for path in files:
        if not path.is_file() or path.stat().st_size > MAX_FILE_BYTES:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        rel = path.relative_to(root)
        if path.name == ".env" or (
            path.name.startswith(".env.") and not path.name.endswith((".example", ".sample", ".template"))
        ):
            hits.append(f"{rel}: environment file is committed")
        for number, line in enumerate(text.splitlines(), 1):
            for label, pattern in SECRET_PATTERNS:
                match = pattern.search(line)
                if match and not PLACEHOLDER.search(match.group(0)):
                    hits.append(f"{rel}:{number}: possible {label}")
    return hits


def run(root: Path, checks: list[Check]) -> None:
    for check in checks:
        if not check.available:
            check.result = "not run"
            continue
        try:
            done = subprocess.run(check.command, cwd=root, capture_output=True, text=True, timeout=600)
        except subprocess.TimeoutExpired:
            check.result, check.output = "error", "timed out after 10 minutes"
            continue
        check.output = (done.stdout + done.stderr).strip()[-4000:]
        check.result = "pass" if done.returncode == 0 else "findings"


def render(checks: list[Check], secrets: list[str] | None) -> str:
    lines = ["| Kind | Check | Installed | Result | Command |", "|---|---|---|---|---|"]
    for check in checks:
        shown = " ".join(check.command)
        lines.append(
            f"| {check.kind} | {check.name} | {'yes' if check.available else 'no'} | {check.result or '-'} | `{shown}` |"
        )
    missing = [c for c in checks if not c.available]
    if missing:
        lines += ["", "Not installed (install only with the user's yes):"]
        lines += [f"- {c.name}: {c.install}" for c in missing]
    if secrets is not None:
        lines += ["", f"Built-in secret scan: {len(secrets)} possible finding(s)."]
        lines += [f"- {hit}" for hit in secrets[:50]]
    for check in checks:
        if check.result in {"findings", "error"} and check.output:
            lines += ["", f"### {check.name}", "", "```", check.output[-1500:], "```"]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("root", nargs="?", default=".")
    parser.add_argument("--run", action="store_true", help="run installed checks and the built-in secret scan")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    root = Path(args.root).resolve()
    checks = plan(root)
    secrets = None
    if args.run:
        run(root, checks)
        secrets = scan_secrets(root)
    if args.json:
        print(json.dumps({"checks": [asdict(c) for c in checks], "secrets": secrets}, indent=2))
    else:
        print(render(checks, secrets))
    if args.run and (secrets or any(c.result in {"findings", "error"} for c in checks)):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
