#!/usr/bin/env python3
"""Score how ready a project is to deploy, from evidence in its files.

Usage:
    ready.py [ROOT]          # scorecard as Markdown; exit 1 if any check fails
    ready.py [ROOT] --json   # the same as JSON

Each check passes, warns or fails, and says what it found. A failed check is something that
breaks or leaks in production (a committed .env, debug mode on). A warning is something a
production service usually needs (a health check, a lockfile, CI). It reads files only;
nothing is built, run or deployed. Standard library only.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "dist", "build", "target", "vendor", "__pycache__", ".next"}
SOURCE_SUFFIXES = {
    ".py",
    ".js",
    ".ts",
    ".tsx",
    ".jsx",
    ".mjs",
    ".go",
    ".rs",
    ".rb",
    ".php",
    ".java",
    ".kt",
    ".cs",
    ".ex",
}
MAX_SOURCE_FILES = 3000
NOT_APP = {"tests", "test", "__tests__", "spec", "fixtures", "testdata", "examples", "docs"}

MANIFEST_LOCKS = {
    "package.json": ("package-lock.json", "pnpm-lock.yaml", "yarn.lock", "bun.lockb", "bun.lock"),
    "pyproject.toml": ("uv.lock", "poetry.lock", "pdm.lock", "requirements.txt", "Pipfile.lock"),
    "Pipfile": ("Pipfile.lock",),
    "Gemfile": ("Gemfile.lock",),
    "composer.json": ("composer.lock",),
    "go.mod": ("go.sum",),
    "Cargo.toml": ("Cargo.lock",),
}
PLATFORM_FILES = (
    "Dockerfile", "Containerfile", "docker-compose.yml", "compose.yaml", "fly.toml", "render.yaml", "railway.json",
    "railway.toml", "vercel.json", "netlify.toml", "Procfile", "app.yaml", "serverless.yml", "wrangler.toml",
    "app.json", "amplify.yml", "firebase.json", "skaffold.yaml",
)  # fmt: skip
RUNTIME_PINS = (
    ".nvmrc",
    ".node-version",
    ".python-version",
    ".tool-versions",
    "rust-toolchain.toml",
    "rust-toolchain",
    ".ruby-version",
    "runtime.txt",
    "mise.toml",
)
HEALTH_ROUTE = re.compile(r"""["'`]/(?:api/)?(?:health|healthz|healthcheck|ready|readyz|livez|ping|status)["'`/]""")
ENV_READ = re.compile(r"process\.env\.|os\.environ|os\.getenv|getenv\(|env::var|ENV\[|import\.meta\.env\.")
DEBUG_ON = [
    ("Django DEBUG = True", re.compile(r"^\s*DEBUG\s*=\s*True\b", re.M), ("settings.py", "settings/")),
    ("Flask debug=True", re.compile(r"\.run\([^)]*debug\s*=\s*True"), ()),
    ("Gin debug mode", re.compile(r"gin\.SetMode\(\s*gin\.DebugMode\s*\)"), ()),
]
SERVER = re.compile(
    r"\.listen\(\s*(?:\d|port|PORT|process\.env)|createServer\(|\bapp\.run\(|uvicorn\.run\(|ListenAndServe\("
    r"|axum::serve\(|HttpServer::new\(|FastAPI\(|Flask\(__name__\)|express\(\)|new Hono\(|Fastify\(|fastify\("
)
IGNORE_MUST = (".env",)


@dataclass
class Result:
    area: str
    check: str
    status: str  # pass, warn, fail, info
    detail: str


def tracked_files(root: Path) -> list[Path]:
    try:
        out = subprocess.run(
            ["git", "ls-files", "-co", "--exclude-standard", "-z"], cwd=root, capture_output=True, check=True
        )
        return [root / name for name in out.stdout.decode().split("\0") if name]
    except (OSError, subprocess.CalledProcessError):
        return [p for p in root.rglob("*") if p.is_file() and not SKIP_DIRS.intersection(p.relative_to(root).parts)]


def committed(root: Path, name: str) -> bool:
    try:
        out = subprocess.run(["git", "ls-files", "--error-unmatch", name], cwd=root, capture_output=True)
    except OSError:
        return (root / name).exists()
    return out.returncode == 0


def read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def assess(root: Path) -> list[Result]:
    results: list[Result] = []

    def add(area: str, check: str, status: str, detail: str) -> None:
        results.append(Result(area, check, status, detail))

    files = tracked_files(root)
    rel = {p.relative_to(root).as_posix() for p in files}
    sources = [
        p
        for p in files
        if p.suffix in SOURCE_SUFFIXES
        and "test" not in p.name.lower()
        and not NOT_APP.intersection(p.relative_to(root).parts)
    ][:MAX_SOURCE_FILES]
    source_text = {p: read(p) for p in sources}

    # Config and secrets
    env_files = sorted(
        r for r in rel if Path(r).name == ".env" or re.fullmatch(r"\.env\.(?!example|sample|template)\w+", Path(r).name)
    )
    committed_env = [r for r in env_files if committed(root, r)]
    if committed_env:
        add(
            "config",
            "No .env committed",
            "fail",
            f"committed: {', '.join(committed_env)}; rotate any real values in it",
        )
    else:
        add("config", "No .env committed", "pass", "none in git")
    reads_env = any(ENV_READ.search(text) for text in source_text.values())
    example = next(
        (r for r in rel if Path(r).name in {".env.example", ".env.sample", ".env.template", "example.env"}), None
    )
    if reads_env and not example:
        add("config", "Environment documented", "warn", "code reads environment variables but there is no .env.example")
    elif example:
        add("config", "Environment documented", "pass", example)
    gitignore = read(root / ".gitignore")
    missing = [entry for entry in IGNORE_MUST if entry not in gitignore]
    add(
        "config",
        ".gitignore covers secrets",
        "warn" if missing else "pass",
        f"add {', '.join(missing)} to .gitignore" if missing else ".env is ignored",
    )
    for label, pattern, scope in DEBUG_ON:
        hits = [
            p
            for p, text in source_text.items()
            if (not scope or any(s in p.as_posix() for s in scope)) and pattern.search(text)
        ]
        if hits:
            add(
                "config",
                f"Debug off ({label})",
                "fail",
                f"{hits[0].relative_to(root)}; read it from the environment and default to off",
            )

    # Build reproducibility
    for manifest, locks in MANIFEST_LOCKS.items():
        if (root / manifest).is_file():
            lock = next((name for name in locks if (root / name).exists()), None)
            add(
                "build", f"Lockfile for {manifest}", "pass" if lock else "warn", lock or "no lockfile; builds can drift"
            )
    pin = next((name for name in RUNTIME_PINS if (root / name).exists()), None)
    engines = '"engines"' in read(root / "package.json")
    add(
        "build",
        "Runtime version pinned",
        "pass" if pin or engines else "warn",
        pin or ("package.json engines" if engines else "no .nvmrc, .python-version or similar"),
    )
    scripts = (
        json.loads(read(root / "package.json") or "{}").get("scripts", {}) if (root / "package.json").is_file() else {}
    )
    if scripts and not ({"build", "start"} & scripts.keys()):
        add("build", "Build or start script", "warn", "package.json has no build or start script")

    # Packaging
    platform = [name for name in PLATFORM_FILES if (root / name).exists()]
    add(
        "deploy",
        "Deploy target defined",
        "pass" if platform else "warn",
        ", ".join(platform) if platform else "no Dockerfile or platform config (fly, render, vercel, Procfile...)",
    )
    dockerfile = root / "Dockerfile" if (root / "Dockerfile").is_file() else root / "Containerfile"
    if dockerfile.is_file():
        text = read(dockerfile)
        bases = re.findall(r"^\s*FROM\s+(\S+)", text, re.M | re.I)
        floating = [
            b
            for b in bases
            if b.endswith(":latest")
            or (":" not in b and "@" not in b and b.lower() != "scratch" and not b.startswith("$"))
        ]
        add(
            "deploy",
            "Base image pinned",
            "warn" if floating else "pass",
            f"pin a version instead of {', '.join(floating)}" if floating else ", ".join(bases),
        )
        add(
            "deploy",
            "Container runs as non-root",
            "pass" if re.search(r"^\s*USER\s+(?!root\b)\S+", text, re.M | re.I) else "warn",
            "USER set" if "USER" in text.upper() else "no USER line; the app runs as root",
        )
        add(
            "deploy",
            ".dockerignore present",
            "pass" if (root / ".dockerignore").is_file() else "warn",
            ".dockerignore"
            if (root / ".dockerignore").is_file()
            else "without it .git, .env and node_modules can land in the image",
        )

    # Operations
    health = [p for p, text in source_text.items() if HEALTH_ROUTE.search(text)]
    if dockerfile.is_file() and "HEALTHCHECK" in read(dockerfile).upper():
        add("operations", "Health check", "pass", "Dockerfile HEALTHCHECK")
    elif health:
        add("operations", "Health check", "pass", f"route in {health[0].relative_to(root)}")
    elif any(SERVER.search(text) for text in source_text.values()):
        add("operations", "Health check", "warn", "a server with no /health or /ready route; load balancers need one")
    migrations = sorted({Path(r).parts[0] for r in rel if re.search(r"(^|/)(migrations|alembic|migrate)/", r)})
    if migrations:
        add(
            "operations",
            "Migrations have a rollback plan",
            "info",
            f"migrations in {', '.join(migrations)}; confirm each can be reversed or is backward compatible",
        )

    # Quality gates
    ci = [
        r
        for r in rel
        if r.startswith(".github/workflows/")
        or r
        in {".gitlab-ci.yml", ".circleci/config.yml", "azure-pipelines.yml", "Jenkinsfile", "bitbucket-pipelines.yml"}
    ]
    add("quality", "CI runs on changes", "pass" if ci else "warn", ", ".join(sorted(ci)[:3]) if ci else "no CI config")
    tests = [r for r in rel if re.search(r"(^|/)(tests?|__tests__|spec)/|(_test|\.test|\.spec|test_)\w*\.\w+$", r)]
    add(
        "quality",
        "Tests exist",
        "pass" if tests else "warn",
        f"{len(tests)} test file{'' if len(tests) == 1 else 's'}" if tests else "no tests found",
    )
    readme = next((r for r in rel if r.lower() in {"readme.md", "readme.rst", "readme.txt", "readme"}), None)
    add("quality", "README", "pass" if readme else "warn", readme or "no README")
    return results


def render(results: list[Result]) -> str:
    icon = {"pass": "pass", "warn": "WARN", "fail": "FAIL", "info": "note"}
    counts = {s: sum(r.status == s for r in results) for s in ("pass", "warn", "fail")}
    verdict = "Not ready" if counts["fail"] else ("Ready with warnings" if counts["warn"] else "Ready")
    lines = [
        f"**{verdict}**: {counts['pass']} pass, {counts['warn']} warn, {counts['fail']} fail",
        "",
        "| Area | Check | Result | Detail |",
        "|---|---|---|---|",
    ]
    order = {"fail": 0, "warn": 1, "info": 2, "pass": 3}
    for r in sorted(results, key=lambda r: order[r.status]):
        lines.append(f"| {r.area} | {r.check} | {icon[r.status]} | {r.detail} |")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("root", nargs="?", default=".")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    results = assess(Path(args.root).resolve())
    print(json.dumps([asdict(r) for r in results], indent=2) if args.json else render(results))
    return 1 if any(r.status == "fail" for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
