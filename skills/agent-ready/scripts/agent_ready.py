#!/usr/bin/env python3
"""Score how well a coding agent can work in a repository, and list the fixes that matter most.

Usage:
    agent_ready.py [ROOT]            # report with a 0-100 score and the top fixes
    agent_ready.py [ROOT] --json
    agent_ready.py [ROOT] --min 70   # exit 1 when the score is below 70 (for CI)

Each check looks for something an agent needs to work without asking: written instructions,
one command to set up, one to test, fast feedback from lint and types, CI that runs the same
commands, and code small enough to read. Checks only look at files; nothing is run.
Standard library only.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

SKIP_DIRS = {
    ".git", "node_modules", "vendor", "dist", "build", "target", ".venv", "venv", "__pycache__",
    ".next", ".nuxt", "coverage", ".tox", ".mypy_cache", ".ruff_cache", ".pytest_cache", "Pods",
}  # fmt: skip
SOURCE_EXT = {".py", ".ts", ".tsx", ".js", ".jsx", ".go", ".rs", ".rb", ".java", ".kt", ".swift", ".cs", ".php"}
BIG_FILE_LINES = 800
MAX_FILES = 4000


@dataclass
class Check:
    id: str
    name: str
    weight: int
    passed: bool
    detail: str
    fix: str


def walk(root: Path):
    """Yield source files, skipping dependency and build folders, capped so huge repos stay fast."""
    count = 0
    stack = [root]
    while stack:
        folder = stack.pop()
        try:
            entries = sorted(folder.iterdir())
        except OSError:
            continue
        for entry in entries:
            if entry.is_dir():
                if entry.name not in SKIP_DIRS and not entry.name.startswith("."):
                    stack.append(entry)
            elif entry.suffix in SOURCE_EXT:
                yield entry
                count += 1
                if count >= MAX_FILES:
                    return


def read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def first(root: Path, *names: str) -> Path | None:
    for name in names:
        if (root / name).exists():
            return root / name
    return None


def package_scripts(root: Path) -> dict[str, str]:
    try:
        return json.loads(read(root / "package.json") or "{}").get("scripts", {}) or {}
    except ValueError:
        return {}


def make_targets(root: Path) -> set[str]:
    text = read(root / "Makefile") + read(root / "justfile")
    return set(re.findall(r"^([A-Za-z][\w-]*)\s*:", text, re.M))


def check_instructions(root: Path) -> Check:
    found = first(root, "AGENTS.md", "CLAUDE.md", ".cursorrules", ".cursor/rules", ".github/copilot-instructions.md")
    return Check(
        "instructions",
        "Agent instructions file",
        15,
        found is not None,
        f"found {found.relative_to(root)}" if found else "no AGENTS.md or CLAUDE.md",
        "Add AGENTS.md with the setup, test and lint commands and the few rules a newcomer would break.",
    )


def check_readme(root: Path) -> Check:
    readme = first(root, "README.md", "README.rst", "README")
    text = read(readme).lower() if readme else ""
    has_run = any(word in text for word in ("install", "getting started", "quick start", "usage", "setup"))
    return Check(
        "readme",
        "README explains how to run it",
        10,
        bool(readme) and has_run,
        "README with setup or usage"
        if has_run
        else ("README has no setup or usage section" if readme else "no README"),
        "Give the README a short Setup section with copy-paste commands.",
    )


def check_test_command(root: Path) -> Check:
    scripts = package_scripts(root)
    targets = make_targets(root)
    pyproject = read(root / "pyproject.toml")
    found = (
        ("test" in scripts and "no test specified" not in scripts["test"])
        or "test" in targets
        or "[tool.pytest" in pyproject
        or (root / "pytest.ini").exists()
        or (root / "Cargo.toml").exists()
        or (root / "go.mod").exists()
        or (root / "tests").is_dir()
    )
    return Check(
        "test",
        "One command runs the tests",
        20,
        found,
        "test command found" if found else "no test script, target or runner config",
        "Add a `test` script (package.json) or `make test` target that runs the whole suite.",
    )


def check_setup(root: Path) -> Check:
    scripts = package_scripts(root)
    targets = make_targets(root)
    found = (
        bool({"setup", "install", "bootstrap", "dev"} & (targets | set(scripts)))
        or first(
            root,
            "scripts/setup.sh",
            "bin/setup",
            ".devcontainer/devcontainer.json",
            "docker-compose.yml",
            "compose.yaml",
        )
        is not None
        or (root / "package.json").exists()
        or (root / "pyproject.toml").exists()
        or (root / "Cargo.toml").exists()
        or (root / "go.mod").exists()
    )
    return Check(
        "setup",
        "Setup is one command",
        10,
        found,
        "setup path found" if found else "no manifest, setup script or devcontainer",
        "Add `make setup` (or a devcontainer) that installs everything a fresh clone needs.",
    )


def check_lint(root: Path) -> Check:
    scripts = package_scripts(root)
    pyproject = read(root / "pyproject.toml")
    found = (
        "lint" in scripts
        or "lint" in make_targets(root)
        or first(
            root,
            "eslint.config.js",
            "eslint.config.mjs",
            ".eslintrc",
            ".eslintrc.json",
            ".eslintrc.js",
            "biome.json",
            "ruff.toml",
            ".ruff.toml",
            ".golangci.yml",
            ".golangci.yaml",
            "clippy.toml",
            ".rubocop.yml",
        )  # fmt: skip
        is not None
        or "[tool.ruff" in pyproject
        or "[tool.flake8" in pyproject
    )
    return Check(
        "lint",
        "A linter is configured",
        10,
        found,
        "lint config found" if found else "no linter config",
        "Configure the standard linter for the language and add a `lint` command.",
    )


def check_types(root: Path) -> Check:
    tsconfig = read(root / "tsconfig.json")
    pyproject = read(root / "pyproject.toml")
    typed_lang = (root / "go.mod").exists() or (root / "Cargo.toml").exists()
    found = (
        re.search(r'"strict"\s*:\s*true', tsconfig) is not None
        or "[tool.mypy" in pyproject
        or "[tool.pyright" in pyproject
        or (root / "mypy.ini").exists()
        or (root / "pyrightconfig.json").exists()
        or typed_lang
    )
    detail = "type checking found" if found else ("tsconfig without strict" if tsconfig else "no type checker")
    return Check(
        "types",
        "Types are checked",
        10,
        found,
        detail,
        "Turn on strict mode (TypeScript) or add mypy/pyright, so wrong code fails before it runs.",
    )


def check_ci(root: Path) -> Check:
    workflows = list((root / ".github" / "workflows").glob("*.y*ml")) if (root / ".github").is_dir() else []
    other = first(root, ".gitlab-ci.yml", ".circleci/config.yml", "azure-pipelines.yml", "bitbucket-pipelines.yml")
    found = bool(workflows) or other is not None
    return Check(
        "ci",
        "CI runs on every change",
        10,
        found,
        f"{len(workflows)} GitHub workflow(s)" if workflows else ("CI config found" if other else "no CI config"),
        "Add CI that runs the same test and lint commands an agent runs locally.",
    )


def check_env(root: Path, sources: list[Path]) -> Check:
    uses_env = any(
        re.search(r"process\.env\.|os\.environ|os\.getenv|std::env::var|os\.Getenv|ENV\[", read(path))
        for path in sources[:400]
    )
    example = first(root, ".env.example", ".env.sample", ".env.template", "env.example")
    passed = example is not None or not uses_env
    detail = (
        "env vars documented" if example else ("code reads env vars, no example file" if uses_env else "no env vars")
    )
    return Check(
        "env",
        "Environment variables are documented",
        5,
        passed,
        detail,
        "Add .env.example listing every variable the code reads, with safe dummy values.",
    )


def check_lockfile(root: Path) -> Check:
    manifests = first(root, "package.json", "pyproject.toml", "Cargo.toml", "go.mod", "Gemfile", "composer.json")
    lock = first(
        root,
        "package-lock.json", "pnpm-lock.yaml", "yarn.lock", "bun.lockb", "bun.lock", "uv.lock", "poetry.lock",
        "requirements.txt", "Pipfile.lock", "Cargo.lock", "go.sum", "Gemfile.lock", "composer.lock",
    )  # fmt: skip
    passed = lock is not None or manifests is None
    return Check(
        "lockfile",
        "Dependencies are pinned",
        5,
        passed,
        f"found {lock.name}" if lock else ("no manifest" if manifests is None else "manifest without a lockfile"),
        "Commit the lockfile so an agent installs the same versions CI does.",
    )


def check_file_size(root: Path, sources: list[Path]) -> Check:
    big = []
    for path in sources:
        lines = read(path).count("\n")
        if lines > BIG_FILE_LINES:
            big.append((lines, path))
    big.sort(reverse=True)
    share = len(big) / len(sources) if sources else 0
    passed = share <= 0.05
    names = ", ".join(f"{p.relative_to(root)} ({n})" for n, p in big[:3])
    return Check(
        "size",
        f"Source files stay under {BIG_FILE_LINES} lines",
        5,
        passed,
        f"{len(big)} of {len(sources)} files are larger" + (f": {names}" if names else ""),
        "Split the largest files by responsibility; agents read whole files and lose track in long ones.",
    )


def is_cli(root: Path) -> bool:
    pkg = read(root / "package.json")
    pyproject = read(root / "pyproject.toml")
    cargo = read(root / "Cargo.toml")
    return '"bin"' in pkg or "[project.scripts]" in pyproject or "[[bin]]" in cargo or (root / "cmd").is_dir()


def check_cli(root: Path, sources: list[Path]) -> Check | None:
    """For command-line tools: agents need help text, machine-readable output and no prompts."""
    if not is_cli(root):
        return None
    text = "\n".join(read(path) for path in sources[:600])
    has_json = bool(re.search(r"--json|--format|--output", text))
    has_noninteractive = bool(re.search(r"--yes|--no-input|--non-interactive|--force|-y\b", text))
    passed = has_json and has_noninteractive
    missing = [name for name, ok in (("--json output", has_json), ("a no-prompt flag", has_noninteractive)) if not ok]
    return Check(
        "cli",
        "The CLI works without a person at the keyboard",
        10,
        passed,
        "has --json and a no-prompt flag" if passed else "missing " + " and ".join(missing),
        "Add --json output and a --yes/--no-input flag, and exit non-zero with a clear message on bad input.",
    )


def score(root: Path) -> tuple[int, list[Check]]:
    sources = list(walk(root))
    checks = [
        check_instructions(root),
        check_readme(root),
        check_test_command(root),
        check_setup(root),
        check_lint(root),
        check_types(root),
        check_ci(root),
        check_env(root, sources),
        check_lockfile(root),
        check_file_size(root, sources),
    ]
    cli = check_cli(root, sources)
    if cli:
        checks.append(cli)
    total = sum(c.weight for c in checks)
    earned = sum(c.weight for c in checks if c.passed)
    return round(100 * earned / total), checks


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("root", nargs="?", default=".", type=Path)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--min", type=int, default=0, help="exit 1 when the score is below this")
    args = parser.parse_args(argv)

    root = args.root.resolve()
    if not root.is_dir():
        print(f"Not a directory: {root}", file=sys.stderr)
        return 2
    total, checks = score(root)
    if args.json:
        print(json.dumps({"score": total, "checks": [asdict(c) for c in checks]}, indent=2))
    else:
        print(f"Agent readiness: {total}/100\n")
        for check in checks:
            mark = "pass" if check.passed else "FAIL"
            print(f"  {mark}  {check.name} ({check.weight}): {check.detail}")
        fixes = sorted((c for c in checks if not c.passed), key=lambda c: -c.weight)
        if fixes:
            print("\nFix first:")
            for number, check in enumerate(fixes[:5], 1):
                print(f"  {number}. {check.fix}")
    return 1 if total < args.min else 0


if __name__ == "__main__":
    sys.exit(main())
