#!/usr/bin/env python3
"""Profile a code repository so an agent can work in it like a long-time maintainer.

Reads the repo (never writes to it unless --write) and reports the stack, the
commands that prove a change works, the layout, the conventions the existing code
already follows, the CI gates and the git habits.

Usage:
    detect.py [ROOT]            print the profile as Markdown
    detect.py [ROOT] --json     print the raw facts as JSON
    detect.py [ROOT] --write    write .luffy/profile.md and .luffy/profile.json
    detect.py [ROOT] --check    exit 0 if the saved profile is current, 1 if stale, 2 if missing

Standard library only. Python 3.8+.
"""

from __future__ import annotations

import argparse
import collections
import datetime as _dt
import fnmatch
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

try:  # Python 3.11+
    import tomllib as _toml
except ImportError:  # pragma: no cover - older interpreters fall back to regex parsing
    _toml = None

PROFILE_DIR = ".luffy"
JUDGMENT_HEADING = "## Judgment"
MAX_FILES = 60000
SAMPLE_FILES_PER_LANGUAGE = 120
SAMPLE_LINES_PER_FILE = 300

IGNORED_DIRS = {
    ".git",
    ".hg",
    ".svn",
    "node_modules",
    "bower_components",
    "vendor",
    "third_party",
    "dist",
    "build",
    "out",
    "target",
    ".next",
    ".nuxt",
    ".svelte-kit",
    ".output",
    ".venv",
    "venv",
    "env",
    ".tox",
    ".nox",
    "__pycache__",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    ".gradle",
    ".idea",
    ".vscode",
    "coverage",
    ".coverage",
    "htmlcov",
    "Pods",
    "DerivedData",
    ".dart_tool",
    "_build",
    "deps",
    ".terraform",
    ".cache",
    PROFILE_DIR,
}
GENERATED_SUFFIXES = (".min.js", ".min.css", ".map", ".lock", ".pb.go", "_pb2.py", ".g.dart", ".freezed.dart")

LANGUAGE_BY_EXT = {
    ".py": "Python",
    ".pyi": "Python",
    ".ipynb": "Jupyter",
    ".js": "JavaScript",
    ".mjs": "JavaScript",
    ".cjs": "JavaScript",
    ".jsx": "JavaScript",
    ".ts": "TypeScript",
    ".tsx": "TypeScript",
    ".mts": "TypeScript",
    ".cts": "TypeScript",
    ".go": "Go",
    ".rs": "Rust",
    ".java": "Java",
    ".kt": "Kotlin",
    ".kts": "Kotlin",
    ".scala": "Scala",
    ".rb": "Ruby",
    ".php": "PHP",
    ".cs": "C#",
    ".fs": "F#",
    ".swift": "Swift",
    ".m": "Objective-C",
    ".mm": "Objective-C",
    ".c": "C",
    ".h": "C/C++ header",
    ".cc": "C++",
    ".cpp": "C++",
    ".cxx": "C++",
    ".hpp": "C++",
    ".dart": "Dart",
    ".ex": "Elixir",
    ".exs": "Elixir",
    ".erl": "Erlang",
    ".clj": "Clojure",
    ".hs": "Haskell",
    ".ml": "OCaml",
    ".lua": "Lua",
    ".r": "R",
    ".jl": "Julia",
    ".sh": "Shell",
    ".bash": "Shell",
    ".zsh": "Shell",
    ".ps1": "PowerShell",
    ".sql": "SQL",
    ".vue": "Vue",
    ".svelte": "Svelte",
    ".astro": "Astro",
    ".html": "HTML",
    ".css": "CSS",
    ".scss": "SCSS",
    ".sass": "SCSS",
    ".less": "Less",
    ".tf": "Terraform",
    ".sol": "Solidity",
    ".zig": "Zig",
    ".nim": "Nim",
}
# Languages that count as "code" when choosing the primary language.
CODE_LANGUAGES = set(LANGUAGE_BY_EXT.values()) - {"HTML", "CSS", "SCSS", "Less", "Jupyter", "SQL", "C/C++ header"}

JS_FRAMEWORKS = {
    "next": "Next.js",
    "react": "React",
    "react-native": "React Native",
    "expo": "Expo",
    "vue": "Vue",
    "nuxt": "Nuxt",
    "svelte": "Svelte",
    "@sveltejs/kit": "SvelteKit",
    "@angular/core": "Angular",
    "solid-js": "Solid",
    "astro": "Astro",
    "@remix-run/react": "Remix",
    "express": "Express",
    "fastify": "Fastify",
    "@nestjs/core": "NestJS",
    "hono": "Hono",
    "koa": "Koa",
    "electron": "Electron",
    "vite": "Vite",
    "webpack": "webpack",
    "tailwindcss": "Tailwind CSS",
    "prisma": "Prisma",
    "@prisma/client": "Prisma",
    "drizzle-orm": "Drizzle",
    "typeorm": "TypeORM",
    "mongoose": "Mongoose",
    "zod": "Zod",
    "trpc": "tRPC",
    "@trpc/server": "tRPC",
    "graphql": "GraphQL",
    "jest": "Jest",
    "vitest": "Vitest",
    "mocha": "Mocha",
    "@playwright/test": "Playwright",
    "cypress": "Cypress",
    "@testing-library/react": "Testing Library",
    "storybook": "Storybook",
    "typescript": "TypeScript",
    "eslint": "ESLint",
    "prettier": "Prettier",
    "@biomejs/biome": "Biome",
}
PY_FRAMEWORKS = {
    "django": "Django",
    "flask": "Flask",
    "fastapi": "FastAPI",
    "starlette": "Starlette",
    "sqlalchemy": "SQLAlchemy",
    "pydantic": "Pydantic",
    "celery": "Celery",
    "alembic": "Alembic",
    "pytest": "pytest",
    "hypothesis": "Hypothesis",
    "numpy": "NumPy",
    "pandas": "pandas",
    "polars": "Polars",
    "torch": "PyTorch",
    "tensorflow": "TensorFlow",
    "jax": "JAX",
    "scikit-learn": "scikit-learn",
    "click": "Click",
    "typer": "Typer",
    "aiohttp": "aiohttp",
    "httpx": "HTTPX",
    "requests": "Requests",
    "langchain": "LangChain",
    "anthropic": "Anthropic SDK",
    "openai": "OpenAI SDK",
    "streamlit": "Streamlit",
    "gradio": "Gradio",
    "scrapy": "Scrapy",
    "ruff": "Ruff",
    "black": "Black",
    "mypy": "mypy",
    "pyright": "Pyright",
}
GO_FRAMEWORKS = {
    "github.com/gin-gonic/gin": "Gin",
    "github.com/labstack/echo": "Echo",
    "github.com/gofiber/fiber": "Fiber",
    "github.com/go-chi/chi": "chi",
    "gorm.io/gorm": "GORM",
    "github.com/spf13/cobra": "Cobra",
    "google.golang.org/grpc": "gRPC",
    "github.com/stretchr/testify": "testify",
    "entgo.io/ent": "ent",
}
RUST_FRAMEWORKS = {
    "tokio": "Tokio",
    "axum": "Axum",
    "actix-web": "Actix Web",
    "rocket": "Rocket",
    "serde": "Serde",
    "clap": "clap",
    "diesel": "Diesel",
    "sqlx": "SQLx",
    "bevy": "Bevy",
    "tauri": "Tauri",
    "reqwest": "reqwest",
    "anyhow": "anyhow",
    "thiserror": "thiserror",
    "tracing": "tracing",
}
RUBY_FRAMEWORKS = {
    "rails": "Rails",
    "sinatra": "Sinatra",
    "rspec": "RSpec",
    "minitest": "Minitest",
    "sidekiq": "Sidekiq",
}
PHP_FRAMEWORKS = {
    "laravel/framework": "Laravel",
    "symfony/": "Symfony",
    "phpunit/phpunit": "PHPUnit",
    "pestphp/pest": "Pest",
}

TOOL_CONFIGS = {
    ".editorconfig": "EditorConfig",
    ".prettierrc": "Prettier",
    "prettier.config.js": "Prettier",
    ".eslintrc": "ESLint",
    ".eslintrc.js": "ESLint",
    ".eslintrc.json": "ESLint",
    ".eslintrc.cjs": "ESLint",
    "eslint.config.js": "ESLint",
    "eslint.config.mjs": "ESLint",
    "eslint.config.ts": "ESLint",
    "biome.json": "Biome",
    "biome.jsonc": "Biome",
    "tsconfig.json": "TypeScript",
    "ruff.toml": "Ruff",
    ".ruff.toml": "Ruff",
    "mypy.ini": "mypy",
    ".flake8": "flake8",
    "pyrightconfig.json": "Pyright",
    ".pre-commit-config.yaml": "pre-commit",
    "tox.ini": "tox",
    "noxfile.py": "nox",
    ".golangci.yml": "golangci-lint",
    ".golangci.yaml": "golangci-lint",
    "rustfmt.toml": "rustfmt",
    ".rustfmt.toml": "rustfmt",
    "clippy.toml": "Clippy",
    ".rubocop.yml": "RuboCop",
    "phpstan.neon": "PHPStan",
    ".php-cs-fixer.php": "PHP CS Fixer",
    ".swiftlint.yml": "SwiftLint",
    "analysis_options.yaml": "Dart analyzer",
    ".stylelintrc": "Stylelint",
    "lefthook.yml": "Lefthook",
    "renovate.json": "Renovate",
    "Dockerfile": "Docker",
    "docker-compose.yml": "Docker Compose",
    "compose.yaml": "Docker Compose",
}
AGENT_DOCS = [
    "CLAUDE.md",
    "AGENTS.md",
    "GEMINI.md",
    ".cursorrules",
    ".windsurfrules",
    ".github/copilot-instructions.md",
    "CONTRIBUTING.md",
    "ARCHITECTURE.md",
    "docs/ARCHITECTURE.md",
    "STYLEGUIDE.md",
    "docs/adr",
    "docs/decisions",
    ".cursor/rules",
]
LAYER_HINTS = {
    "hexagonal / clean architecture": {
        "domain",
        "application",
        "infrastructure",
        "adapters",
        "ports",
        "usecases",
        "use_cases",
        "entities",
    },
    "MVC": {"controllers", "models", "views"},
    "layered services": {"handlers", "services", "repositories", "repository", "dao"},
    "feature folders": {"features", "modules", "slices"},
    "Go standard layout": {"cmd", "internal", "pkg"},
    "React app structure": {"components", "hooks", "pages", "app", "lib", "store", "contexts"},
}
TEST_PATTERNS = [
    ("test_*.py", "test_<name>.py"),
    ("*_test.py", "<name>_test.py"),
    ("*.test.ts", "<name>.test.ts"),
    ("*.test.tsx", "<name>.test.tsx"),
    ("*.spec.ts", "<name>.spec.ts"),
    ("*.spec.tsx", "<name>.spec.tsx"),
    ("*.test.js", "<name>.test.js"),
    ("*.spec.js", "<name>.spec.js"),
    ("*_test.go", "<name>_test.go"),
    ("*_spec.rb", "<name>_spec.rb"),
    ("*_test.rb", "<name>_test.rb"),
    ("*Test.java", "<Name>Test.java"),
    ("*Tests.cs", "<Name>Tests.cs"),
    ("*Test.php", "<Name>Test.php"),
    ("*_test.dart", "<name>_test.dart"),
    ("*_test.exs", "<name>_test.exs"),
    ("*Tests.swift", "<Name>Tests.swift"),
]
CONVENTIONAL_COMMIT = re.compile(
    r"^(feat|fix|chore|docs|refactor|test|tests|perf|build|ci|style|revert)(\([^)]*\))?!?: "
)
TICKET_REF = re.compile(r"\b[A-Z][A-Z0-9]+-\d+\b|#\d+")


# --------------------------------------------------------------------------- files


def run_git(root: Path, *args: str) -> str | None:
    try:
        out = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, timeout=20, check=False)
    except (OSError, subprocess.SubprocessError):
        return None
    return out.stdout if out.returncode == 0 else None


def list_files(root: Path) -> list[str]:
    """Repo-relative POSIX paths, honouring .gitignore when the root is a git checkout."""
    listed = run_git(root, "ls-files", "-co", "--exclude-standard")
    if listed is not None:
        paths = [p for p in listed.splitlines() if p and not _ignored(p)]
    else:
        paths = []
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [
                d
                for d in dirnames
                if (d not in IGNORED_DIRS and not d.startswith(".")) or d in {".github", ".claude", ".cursor", ".husky"}
            ]
            rel_dir = Path(dirpath).relative_to(root)
            for name in filenames:
                rel = (rel_dir / name).as_posix()
                if not _ignored(rel):
                    paths.append(rel)
            if len(paths) > MAX_FILES:
                break
    return sorted(paths[:MAX_FILES])


def _ignored(rel: str) -> bool:
    parts = rel.split("/")
    if any(part in IGNORED_DIRS for part in parts[:-1]):
        return True
    return rel.endswith(GENERATED_SUFFIXES)


def read_text(path: Path, limit: int = 400_000) -> str:
    try:
        with path.open("r", encoding="utf-8", errors="replace") as handle:
            return handle.read(limit)
    except OSError:
        return ""


def load_toml(path: Path) -> dict:
    text = read_text(path)
    if not text:
        return {}
    if _toml is not None:
        try:
            return _toml.loads(text)
        except Exception:  # malformed TOML in the wild should not stop profiling
            return {}
    return {"_raw": text}


def load_json(path: Path) -> dict:
    try:
        data = json.loads(read_text(path))
    except (ValueError, TypeError):
        return {}
    return data if isinstance(data, dict) else {}


# --------------------------------------------------------------------------- stack


def detect_languages(files: list[str]) -> list[dict]:
    counts: collections.Counter[str] = collections.Counter()
    for rel in files:
        lang = LANGUAGE_BY_EXT.get(Path(rel).suffix.lower())
        if lang:
            counts[lang] += 1
    total = sum(counts.values()) or 1
    return [{"language": lang, "files": n, "share": round(n / total, 3)} for lang, n in counts.most_common()]


def primary_language(languages: list[dict]) -> str | None:
    for entry in languages:
        if entry["language"] in CODE_LANGUAGES:
            return entry["language"]
    return languages[0]["language"] if languages else None


def find_named(files: list[str], name: str, max_depth: int = 3) -> list[str]:
    return [f for f in files if f.rsplit("/", 1)[-1] == name and f.count("/") < max_depth]


def detect_package_managers(file_set: set[str]) -> dict:
    found = {}
    checks = [
        ("pnpm-lock.yaml", "javascript", "pnpm"),
        ("yarn.lock", "javascript", "yarn"),
        ("bun.lockb", "javascript", "bun"),
        ("bun.lock", "javascript", "bun"),
        ("package-lock.json", "javascript", "npm"),
        ("deno.lock", "javascript", "deno"),
        ("uv.lock", "python", "uv"),
        ("poetry.lock", "python", "poetry"),
        ("pdm.lock", "python", "pdm"),
        ("Pipfile.lock", "python", "pipenv"),
        ("Cargo.lock", "rust", "cargo"),
        ("go.sum", "go", "go"),
        ("Gemfile.lock", "ruby", "bundler"),
        ("composer.lock", "php", "composer"),
        ("pubspec.lock", "dart", "pub"),
        ("mix.lock", "elixir", "mix"),
    ]
    for lockfile, ecosystem, manager in checks:
        if lockfile in file_set and ecosystem not in found:
            found[ecosystem] = manager
    if "package.json" in file_set and "javascript" not in found:
        found["javascript"] = "npm"
    if "javascript" in found and "package.json" in file_set:
        declared = load_json_cached("package.json").get("packageManager", "")
        if isinstance(declared, str) and declared:
            found["javascript"] = declared.split("@", 1)[0]
    if "python" not in found and ({"pyproject.toml", "requirements.txt", "setup.py"} & file_set):
        found["python"] = "pip"
    return found


_JSON_CACHE: dict[str, dict] = {}
_ROOT: Path = Path(".")


def load_json_cached(rel: str) -> dict:
    if rel not in _JSON_CACHE:
        _JSON_CACHE[rel] = load_json(_ROOT / rel)
    return _JSON_CACHE[rel]


def js_dependencies(root: Path, files: list[str]) -> set[str]:
    deps: set[str] = set()
    for rel in find_named(files, "package.json"):
        data = load_json(root / rel)
        for key in ("dependencies", "devDependencies", "peerDependencies"):
            section = data.get(key)
            if isinstance(section, dict):
                deps.update(section)
    return deps


def python_dependencies(root: Path, files: list[str]) -> set[str]:
    deps: set[str] = set()
    name_re = re.compile(r"^\s*([A-Za-z0-9][A-Za-z0-9._-]*)")
    for rel in find_named(files, "pyproject.toml"):
        data = load_toml(root / rel)
        raw = data.get("_raw")
        if raw:
            deps.update(m.lower() for m in re.findall(r'"([A-Za-z0-9][A-Za-z0-9._-]*)[^"]*"', raw))
            continue
        project = data.get("project", {})
        candidates = list(project.get("dependencies", []))
        for group in project.get("optional-dependencies", {}).values():
            candidates.extend(group)
        for group in data.get("dependency-groups", {}).values():
            candidates.extend(g for g in group if isinstance(g, str))
        poetry = data.get("tool", {}).get("poetry", {})
        candidates.extend(poetry.get("dependencies", {}))
        candidates.extend(poetry.get("dev-dependencies", {}))
        for group in poetry.get("group", {}).values():
            candidates.extend(group.get("dependencies", {}))
        for item in candidates:
            match = name_re.match(str(item))
            if match:
                deps.add(match.group(1).lower())
        deps.update(name.lower() for name in data.get("tool", {}) if isinstance(name, str))
    for rel in files:
        base = rel.rsplit("/", 1)[-1]
        if fnmatch.fnmatch(base, "requirements*.txt") and rel.count("/") < 3:
            for line in read_text(root / rel).splitlines():
                match = name_re.match(line)
                if match and not line.lstrip().startswith(("#", "-")):
                    deps.add(match.group(1).lower())
    return deps


def go_dependencies(root: Path, files: list[str]) -> set[str]:
    deps: set[str] = set()
    for rel in find_named(files, "go.mod"):
        deps.update(re.findall(r"^\s*(?:require\s+)?([a-z0-9.\-]+\.[a-z]+/[^\s]+)\s+v\d", read_text(root / rel), re.M))
    return deps


def rust_dependencies(root: Path, files: list[str]) -> set[str]:
    deps: set[str] = set()
    for rel in find_named(files, "Cargo.toml"):
        data = load_toml(root / rel)
        if "_raw" in data:
            deps.update(re.findall(r"^([a-z0-9_\-]+)\s*=", data["_raw"], re.M))
            continue
        for key in ("dependencies", "dev-dependencies"):
            deps.update(data.get(key, {}))
        deps.update(data.get("workspace", {}).get("dependencies", {}))
    return deps


def match_frameworks(deps: set[str], table: dict[str, str], prefix: bool = False) -> list[str]:
    hits = []
    for key, label in table.items():
        found = any(d.startswith(key) for d in deps) if prefix else key in deps
        if found and label not in hits:
            hits.append(label)
    return hits


def detect_frameworks(root: Path, files: list[str], file_set: set[str]) -> dict:
    result: dict[str, list[str]] = {}
    js = js_dependencies(root, files)
    if js:
        result["javascript"] = match_frameworks(js, JS_FRAMEWORKS)
    py = python_dependencies(root, files)
    if py:
        result["python"] = match_frameworks(py, PY_FRAMEWORKS)
    go = go_dependencies(root, files)
    if go:
        result["go"] = match_frameworks(go, GO_FRAMEWORKS, prefix=True)
    rs = rust_dependencies(root, files)
    if rs:
        result["rust"] = match_frameworks(rs, RUST_FRAMEWORKS)
    if "Gemfile" in file_set:
        gems = set(re.findall(r"""^\s*gem\s+['"]([^'"]+)""", read_text(root / "Gemfile"), re.M))
        result["ruby"] = match_frameworks(gems, RUBY_FRAMEWORKS)
    if "composer.json" in file_set:
        data = load_json(root / "composer.json")
        pkgs = set(data.get("require", {})) | set(data.get("require-dev", {}))
        result["php"] = match_frameworks(pkgs, PHP_FRAMEWORKS, prefix=True)
    if "pubspec.yaml" in file_set and "flutter:" in read_text(root / "pubspec.yaml"):
        result["dart"] = ["Flutter"]
    if "mix.exs" in file_set and ":phoenix" in read_text(root / "mix.exs"):
        result["elixir"] = ["Phoenix"]
    gradle = [f for f in files if f.endswith(("build.gradle", "build.gradle.kts", "pom.xml")) and f.count("/") < 3]
    if gradle:
        text = " ".join(read_text(root / g) for g in gradle)
        jvm = [
            label
            for key, label in (
                ("spring-boot", "Spring Boot"),
                ("io.ktor", "Ktor"),
                ("quarkus", "Quarkus"),
                ("junit", "JUnit"),
            )
            if key in text
        ]
        if "com.android" in text:
            jvm.append("Android")
        result["jvm"] = jvm
    return {k: v for k, v in result.items() if v}


# --------------------------------------------------------------------------- commands


def js_run(manager: str, script: str) -> str:
    if manager == "npm":
        return "npm test" if script == "test" else f"npm run {script}"
    if manager == "deno":
        return f"deno task {script}"
    return f"{manager} {script}" if manager in {"yarn", "pnpm", "bun"} else f"npm run {script}"


def py_run(manager: str | None, tool: str) -> str:
    return {
        "uv": f"uv run {tool}",
        "poetry": f"poetry run {tool}",
        "pdm": f"pdm run {tool}",
        "pipenv": f"pipenv run {tool}",
    }.get(manager or "", tool)


def detect_commands(root: Path, files: list[str], file_set: set[str], managers: dict, frameworks: dict) -> list[dict]:
    """Commands an agent should run to prove a change. Explicit project scripts win over guesses."""
    commands: list[dict] = []
    seen: set[str] = set()

    def add(kind: str, command: str, source: str) -> None:
        if command not in seen:
            seen.add(command)
            commands.append({"kind": kind, "command": command, "source": source})

    kinds = {
        "test": "test",
        "tests": "test",
        "test:unit": "test",
        "test:e2e": "e2e",
        "e2e": "e2e",
        "lint": "lint",
        "lint:fix": "fix",
        "typecheck": "typecheck",
        "type-check": "typecheck",
        "check": "check",
        "check-types": "typecheck",
        "tsc": "typecheck",
        "format": "fix",
        "fmt": "fix",
        "format:check": "format",
        "build": "build",
        "dev": "dev",
        "start": "run",
        "verify": "check",
        "ci": "check",
    }
    if "package.json" in file_set:
        manager = managers.get("javascript", "npm")
        scripts = load_json_cached("package.json").get("scripts", {})
        if isinstance(scripts, dict):
            for name in scripts:
                if name in kinds:
                    add(kinds[name], js_run(manager, name), "package.json scripts")
        deps = js_dependencies(root, files)
        if "typescript" in deps and not any(c["kind"] == "typecheck" for c in commands):
            add("typecheck", "npx tsc --noEmit", "inferred: typescript dependency")

    makefile = next((f for f in ("Makefile", "makefile", "GNUmakefile") if f in file_set), None)
    if makefile:
        for target in re.findall(r"^([A-Za-z0-9][A-Za-z0-9_.\-]*)\s*:(?!=)", read_text(root / makefile), re.M):
            kind = kinds.get(target) or kinds.get(target.split("-")[0])
            if kind:
                add(kind, f"make {target}", "Makefile")
    if "justfile" in file_set or "Justfile" in file_set:
        text = read_text(root / ("justfile" if "justfile" in file_set else "Justfile"))
        for recipe in re.findall(r"^([A-Za-z0-9][A-Za-z0-9_\-]*)[^\n:=]*:(?!=)", text, re.M):
            if recipe in kinds:
                add(kinds[recipe], f"just {recipe}", "justfile")

    py_tools = set(frameworks.get("python", []))
    pm = managers.get("python")
    if "pytest" in py_tools or any(Path(f).name.startswith("test_") and f.endswith(".py") for f in files):
        add("test", py_run(pm, "pytest"), "inferred: pytest tests")
    if "Ruff" in py_tools or "ruff.toml" in file_set or ".ruff.toml" in file_set:
        add("lint", py_run(pm, "ruff check ."), "inferred: ruff config")
        add("format", py_run(pm, "ruff format --check ."), "inferred: ruff config")
    elif "Black" in py_tools:
        add("format", py_run(pm, "black --check ."), "inferred: black")
    if "mypy" in py_tools or "mypy.ini" in file_set:
        add("typecheck", py_run(pm, "mypy ."), "inferred: mypy")
    if "Pyright" in py_tools or "pyrightconfig.json" in file_set:
        add("typecheck", py_run(pm, "pyright"), "inferred: pyright")
    if "tox.ini" in file_set:
        add("check", "tox", "tox.ini")
    if "manage.py" in file_set:
        add("test", py_run(pm, "python manage.py test"), "Django manage.py")

    if "go.mod" in file_set:
        add("build", "go build ./...", "go.mod")
        add("test", "go test ./...", "go.mod")
        add("lint", "go vet ./...", "go.mod")
        if ".golangci.yml" in file_set or ".golangci.yaml" in file_set:
            add("lint", "golangci-lint run", "golangci config")
    if "Cargo.toml" in file_set:
        add("build", "cargo build", "Cargo.toml")
        add("test", "cargo test", "Cargo.toml")
        add("lint", "cargo clippy --all-targets -- -D warnings", "Cargo.toml")
        add("format", "cargo fmt --check", "Cargo.toml")
    if "Gemfile" in file_set:
        ruby = frameworks.get("ruby", [])
        add("test", "bundle exec rspec" if "RSpec" in ruby else "bundle exec rake test", "Gemfile")
        if ".rubocop.yml" in file_set:
            add("lint", "bundle exec rubocop", ".rubocop.yml")
    if "composer.json" in file_set:
        scripts = load_json(root / "composer.json").get("scripts", {})
        if isinstance(scripts, dict) and "test" in scripts:
            add("test", "composer test", "composer.json scripts")
        elif "PHPUnit" in frameworks.get("php", []):
            add("test", "vendor/bin/phpunit", "inferred: phpunit")
    if any(f.endswith((".sln", ".csproj", ".fsproj")) and f.count("/") < 3 for f in files):
        add("build", "dotnet build", ".NET project")
        add("test", "dotnet test", ".NET project")
    if "gradlew" in file_set:
        add("build", "./gradlew build", "gradle wrapper")
        add("test", "./gradlew test", "gradle wrapper")
    elif "pom.xml" in file_set:
        add("test", "mvn -q test", "pom.xml")
    if "pubspec.yaml" in file_set:
        flutter = "Flutter" in frameworks.get("dart", [])
        add("test", "flutter test" if flutter else "dart test", "pubspec.yaml")
        add("lint", "flutter analyze" if flutter else "dart analyze", "pubspec.yaml")
    if "mix.exs" in file_set:
        add("test", "mix test", "mix.exs")
        add("format", "mix format --check-formatted", "mix.exs")
    if "Package.swift" in file_set:
        add("build", "swift build", "Package.swift")
        add("test", "swift test", "Package.swift")
    if "deno.json" in file_set or "deno.jsonc" in file_set:
        add("test", "deno test", "deno config")
        add("lint", "deno lint", "deno config")
    if "CMakeLists.txt" in file_set and not makefile:
        add("build", "cmake -S . -B build && cmake --build build", "CMakeLists.txt")
    if ".pre-commit-config.yaml" in file_set:
        add("check", "pre-commit run --all-files", ".pre-commit-config.yaml")
    return commands


def detect_ci(root: Path, files: list[str]) -> dict:
    systems = []
    run_steps: list[str] = []
    workflows = [f for f in files if f.startswith(".github/workflows/") and f.endswith((".yml", ".yaml"))]
    if workflows:
        systems.append("GitHub Actions")
        for wf in workflows:
            text = read_text(root / wf)
            for match in re.finditer(r"^\s*-?\s*run:\s*(\|[-+]?|>[-+]?)?\s*(.*)$", text, re.M):
                block_marker, inline = match.group(1), match.group(2).strip()
                if inline and not block_marker:
                    run_steps.append(inline)
                elif block_marker:
                    indent = None
                    for line in text[match.end() :].splitlines()[1:]:
                        if not line.strip():
                            continue
                        current = len(line) - len(line.lstrip())
                        indent = indent if indent is not None else current
                        if current < indent:
                            break
                        run_steps.append(line.strip())
    for marker, label in (
        (".gitlab-ci.yml", "GitLab CI"),
        (".circleci/config.yml", "CircleCI"),
        ("Jenkinsfile", "Jenkins"),
        ("azure-pipelines.yml", "Azure Pipelines"),
        ("bitbucket-pipelines.yml", "Bitbucket Pipelines"),
        (".travis.yml", "Travis CI"),
    ):
        if marker in files:
            systems.append(label)
    interesting = re.compile(
        r"\b(test|lint|check|build|typecheck|tsc|vet|clippy|fmt|format|ruff|mypy|pytest|eslint|prettier|biome|cargo|go |make|tox|nox|phpunit|rspec)\b"
    )
    command_like = re.compile(r"^(\./)?[A-Za-z][\w.\-/]*(\s|$)")
    assignment = re.compile(r"^\w+\s*=")
    gates = []
    for step in run_steps:
        if (
            interesting.search(step)
            and command_like.match(step)
            and not assignment.match(step)
            and not step.startswith(
                ("echo", "if ", "then", "fi", "for ", "do", "done", "throw", "test ", "exit", "export ")
            )
            and step not in gates
        ):
            gates.append(step)
    return {"systems": systems, "workflows": workflows, "gates": gates[:20]}


# --------------------------------------------------------------------------- layout


def detect_layout(root: Path, files: list[str], file_set: set[str]) -> dict:
    top: collections.Counter[str] = collections.Counter()
    all_dirs: set[str] = set()
    for rel in files:
        parts = rel.split("/")
        if len(parts) > 1:
            top[parts[0]] += 1
        for part in parts[:-1]:
            all_dirs.add(part.lower())
    patterns = [name for name, markers in LAYER_HINTS.items() if len(markers & all_dirs) >= 2]

    entry_candidates = [
        "main.py",
        "__main__.py",
        "app.py",
        "manage.py",
        "wsgi.py",
        "asgi.py",
        "cli.py",
        "src/main.rs",
        "src/lib.rs",
        "main.go",
        "index.ts",
        "index.js",
        "src/index.ts",
        "src/index.js",
        "src/main.ts",
        "src/main.tsx",
        "src/App.tsx",
        "src/app.ts",
        "server.ts",
        "server.js",
        "app/layout.tsx",
        "app/page.tsx",
        "pages/_app.tsx",
        "src/app/layout.tsx",
        "Program.cs",
        "lib/main.dart",
        "config/routes.rb",
        "routes/web.php",
        "src/main/java",
    ]
    entries = [c for c in entry_candidates if c in file_set]
    entries += [f for f in files if re.fullmatch(r"cmd/[^/]+/main\.go", f)]
    entries += [f for f in files if re.fullmatch(r"src/[^/]+/__main__\.py", f)]
    if "package.json" in file_set:
        data = load_json_cached("package.json")
        for key in ("main", "module"):
            value = data.get(key)
            if isinstance(value, str) and value.lstrip("./") in file_set:
                entries.append(value.lstrip("./"))
        bins = data.get("bin")
        if isinstance(bins, dict):
            entries += [v.lstrip("./") for v in bins.values() if isinstance(v, str)]
        elif isinstance(bins, str):
            entries.append(bins.lstrip("./"))
    return {
        "top_level": [{"dir": d, "files": n} for d, n in top.most_common(15)],
        "patterns": patterns,
        "entry_points": list(dict.fromkeys(entries))[:12],
        "src_layout": any(f.startswith("src/") for f in files),
    }


def detect_workspaces(root: Path, files: list[str], file_set: set[str]) -> dict:
    tools = []
    packages: list[str] = []
    if "pnpm-workspace.yaml" in file_set:
        tools.append("pnpm workspaces")
    if "package.json" in file_set and load_json_cached("package.json").get("workspaces"):
        tools.append("npm/yarn workspaces")
    for marker, label in (
        ("turbo.json", "Turborepo"),
        ("nx.json", "Nx"),
        ("lerna.json", "Lerna"),
        ("go.work", "Go workspace"),
    ):
        if marker in file_set:
            tools.append(label)
    if "Cargo.toml" in file_set and "[workspace]" in read_text(root / "Cargo.toml"):
        tools.append("Cargo workspace")
    manifests = ("package.json", "pyproject.toml", "go.mod", "Cargo.toml", "composer.json", "pubspec.yaml")
    for rel in files:
        if rel.count("/") in (1, 2) and rel.rsplit("/", 1)[-1] in manifests:
            packages.append(rel.rsplit("/", 1)[0])
    packages = sorted(set(packages))
    if packages and not tools and len(packages) >= 2:
        tools.append("multiple packages")
    return {"tools": tools, "packages": packages[:40]}


def detect_tests(files: list[str]) -> dict:
    counts: collections.Counter[str] = collections.Counter()
    locations: collections.Counter[str] = collections.Counter()
    for rel in files:
        base = rel.rsplit("/", 1)[-1]
        for pattern, label in TEST_PATTERNS:
            if fnmatch.fnmatch(base, pattern):
                counts[label] += 1
                parts = rel.split("/")
                if any(p in {"tests", "test", "__tests__", "spec", "specs", "e2e"} for p in parts[:-1]):
                    locations["in a separate test directory"] += 1
                else:
                    locations["next to the code"] += 1
                break
    return {
        "naming": [label for label, _ in counts.most_common(3)],
        "count": sum(counts.values()),
        "location": locations.most_common(1)[0][0] if locations else None,
    }


# --------------------------------------------------------------------------- conventions


def case_style(stem: str) -> str | None:
    if not re.search(r"[A-Za-z]", stem) or len(stem) < 3:
        return None
    if "-" in stem and stem == stem.lower():
        return "kebab-case"
    if "_" in stem and stem == stem.lower():
        return "snake_case"
    if stem[0].isupper() and re.search(r"[a-z]", stem) and "_" not in stem and "-" not in stem:
        return "PascalCase"
    if stem[0].islower() and re.search(r"[A-Z]", stem) and "_" not in stem and "-" not in stem:
        return "camelCase"
    if stem == stem.lower() and stem.isalnum():
        return "lowercase"
    return None


def detect_conventions(root: Path, files: list[str]) -> dict:
    by_language: dict[str, list[str]] = collections.defaultdict(list)
    for rel in files:
        lang = LANGUAGE_BY_EXT.get(Path(rel).suffix.lower())
        if lang in CODE_LANGUAGES:
            by_language[lang].append(rel)

    conventions: dict[str, dict] = {}
    ranked = sorted(by_language.items(), key=lambda kv: -len(kv[1]))[:3]
    for lang, paths in ranked:
        sample = paths[:: max(1, len(paths) // SAMPLE_FILES_PER_LANGUAGE)][:SAMPLE_FILES_PER_LANGUAGE]
        indent_kinds: collections.Counter[str] = collections.Counter()
        widths: collections.Counter[int] = collections.Counter()
        quotes: collections.Counter[str] = collections.Counter()
        semicolon_lines = code_lines = comment_lines = 0
        lengths: list[int] = []
        names: collections.Counter[str] = collections.Counter()
        for rel in sample:
            style = case_style(Path(rel).stem.split(".")[0])
            if style:
                names[style] += 1
            previous = 0
            for raw in read_text(root / rel, 60_000).splitlines()[:SAMPLE_LINES_PER_FILE]:
                if not raw.strip():
                    continue
                stripped = raw.lstrip()
                lead = raw[: len(raw) - len(stripped)]
                if lead.startswith("\t"):
                    indent_kinds["tabs"] += 1
                elif lead:
                    indent_kinds["spaces"] += 1
                    delta = len(lead) - previous
                    if delta in (2, 3, 4, 8):
                        widths[delta] += 1
                previous = len(lead) if not lead.startswith("\t") else previous
                lengths.append(len(raw.rstrip()))
                if stripped.startswith(("#", "//", "/*", "*", "--")):
                    comment_lines += 1
                    continue
                code_lines += 1
                if lang in {"JavaScript", "TypeScript"}:
                    if stripped.rstrip().endswith(";"):
                        semicolon_lines += 1
                if lang in {"JavaScript", "TypeScript", "Python", "Ruby", "PHP", "Dart"}:
                    quotes["single"] += len(re.findall(r"'[^'\n]{0,80}'", stripped))
                    quotes["double"] += len(re.findall(r'"[^"\n]{0,80}"', stripped))
        entry: dict = {"files": len(paths)}
        if indent_kinds:
            kind = indent_kinds.most_common(1)[0][0]
            entry["indent"] = "tabs" if kind == "tabs" else f"{widths.most_common(1)[0][0] if widths else 4} spaces"
        if lengths:
            lengths.sort()
            entry["line_length_p95"] = lengths[int(len(lengths) * 0.95) - 1]
        if names:
            entry["file_naming"] = names.most_common(1)[0][0]
        if sum(quotes.values()) >= 20:
            entry["quotes"] = quotes.most_common(1)[0][0]
        if lang in {"JavaScript", "TypeScript"} and code_lines >= 50:
            entry["semicolons"] = semicolon_lines / code_lines > 0.3
        if code_lines:
            entry["comment_ratio"] = round(comment_lines / (code_lines + comment_lines), 3)
        conventions[lang] = entry
    editorconfig = read_text(root / ".editorconfig")
    if editorconfig:
        conventions["_editorconfig"] = {
            k: v
            for k, v in re.findall(
                r"^\s*(indent_style|indent_size|max_line_length|end_of_line)\s*=\s*(\S+)", editorconfig, re.M
            )
        }
    return conventions


# --------------------------------------------------------------------------- git


def detect_git(root: Path) -> dict:
    if run_git(root, "rev-parse", "--is-inside-work-tree") is None:
        return {"repo": False}
    info: dict = {"repo": True}
    head = run_git(root, "symbolic-ref", "--short", "refs/remotes/origin/HEAD")
    current = run_git(root, "rev-parse", "--abbrev-ref", "HEAD")
    info["default_branch"] = (head or "").strip().split("/", 1)[-1] or (current or "").strip() or None
    info["current_branch"] = (current or "").strip() or None
    log = run_git(root, "log", "-n", "100", "--pretty=format:%s")
    subjects = [s for s in (log or "").splitlines() if s and not s.startswith("Merge ")]
    if subjects:
        conventional = sum(bool(CONVENTIONAL_COMMIT.match(s)) for s in subjects)
        tickets = sum(bool(TICKET_REF.search(s)) for s in subjects)
        lengths = sorted(len(s) for s in subjects)
        info["commits_sampled"] = len(subjects)
        info["conventional_commits"] = round(conventional / len(subjects), 2)
        info["ticket_refs"] = round(tickets / len(subjects), 2)
        info["subject_length_median"] = lengths[len(lengths) // 2]
        info["recent_subjects"] = subjects[:5]
    churn = run_git(root, "log", "-n", "200", "--name-only", "--pretty=format:")
    if churn:
        dirs: collections.Counter[str] = collections.Counter()
        for path in churn.splitlines():
            if path and not _ignored(path):
                dirs[path.rsplit("/", 1)[0] if "/" in path else "."] += 1
        info["hot_paths"] = [d for d, _ in dirs.most_common(8)]
    return info


# --------------------------------------------------------------------------- assemble


def fingerprint(root: Path, file_set: set[str]) -> str:
    """Hash of the files that define the stack. A change here means the profile may be stale."""
    keys = sorted(
        f
        for f in file_set
        if f.count("/") < 2
        and (
            f.rsplit("/", 1)[-1]
            in {
                "package.json",
                "pyproject.toml",
                "go.mod",
                "Cargo.toml",
                "Gemfile",
                "composer.json",
                "pubspec.yaml",
                "mix.exs",
                "Package.swift",
                "Makefile",
                "justfile",
                "pom.xml",
                "build.gradle",
                "build.gradle.kts",
                "tsconfig.json",
                "deno.json",
                "requirements.txt",
            }
            or f.rsplit("/", 1)[-1] in TOOL_CONFIGS
            or f.startswith(".github/workflows/")
        )
    )
    digest = hashlib.sha256()
    for rel in keys:
        digest.update(rel.encode())
        digest.update(read_text(root / rel).encode())
    return digest.hexdigest()[:16]


def profile(root: Path) -> dict:
    global _ROOT
    _ROOT = root
    _JSON_CACHE.clear()
    files = list_files(root)
    file_set = set(files)
    languages = detect_languages(files)
    primary = primary_language(languages)
    managers = detect_package_managers(file_set)
    frameworks = detect_frameworks(root, files, file_set)
    tools = sorted({label for name, label in TOOL_CONFIGS.items() if name in file_set})
    if any(f.startswith(".husky/") for f in files):
        tools.append("Husky")
    name = root.resolve().name
    if "package.json" in file_set:
        name = load_json_cached("package.json").get("name") or name
    elif "pyproject.toml" in file_set:
        name = load_toml(root / "pyproject.toml").get("project", {}).get("name") or name
    return {
        "name": name,
        "generated": _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "fingerprint": fingerprint(root, file_set),
        "file_count": len(files),
        "languages": languages[:8],
        "primary_language": primary,
        "package_managers": managers,
        "frameworks": frameworks,
        "tooling": tools,
        "commands": detect_commands(root, files, file_set, managers, frameworks),
        "layout": detect_layout(root, files, file_set),
        "workspaces": detect_workspaces(root, files, file_set),
        "tests": detect_tests(files),
        "conventions": detect_conventions(root, files),
        "ci": detect_ci(root, files),
        "git": detect_git(root),
        "agent_docs": [d for d in AGENT_DOCS if d in file_set or any(f.startswith(d + "/") for f in files)],
    }


# --------------------------------------------------------------------------- render


def render_markdown(p: dict) -> str:
    out: list[str] = []
    w = out.append
    w(f"# Project profile: {p['name']}")
    w("")
    w(f"<!-- luffy fingerprint={p['fingerprint']} generated={p['generated']} -->")
    w(
        "Generated by `luffy/scripts/detect.py`. Facts below are measured; the Judgment section is written by the agent after reading code."
    )
    w("")
    w("## Stack")
    langs = ", ".join(f"{lang['language']} ({lang['files']})" for lang in p["languages"][:5]) or "none detected"
    w(f"- Languages: {langs}")
    w(f"- Primary: {p['primary_language'] or 'unknown'}")
    if p["package_managers"]:
        w("- Package managers: " + ", ".join(f"{eco}: {pm}" for eco, pm in p["package_managers"].items()))
    labels = {
        "javascript": "JavaScript/TypeScript",
        "python": "Python",
        "go": "Go",
        "rust": "Rust",
        "ruby": "Ruby",
        "php": "PHP",
        "dart": "Dart",
        "elixir": "Elixir",
        "jvm": "JVM",
    }
    for eco, names in p["frameworks"].items():
        w(f"- {labels.get(eco, eco)} libraries: {', '.join(names)}")
    if p["tooling"]:
        w(f"- Tooling configs: {', '.join(p['tooling'])}")
    if p["workspaces"]["tools"]:
        w(f"- Monorepo: {', '.join(p['workspaces']['tools'])}; packages: {', '.join(p['workspaces']['packages'][:12])}")
    w("")
    w("## Commands")
    if p["commands"]:
        w("Run the ones that apply before calling any change done.")
        w("")
        w("| Kind | Command | From |")
        w("|---|---|---|")
        for c in p["commands"]:
            w(f"| {c['kind']} | `{c['command']}` | {c['source']} |")
    else:
        w("No build, test or lint commands found. Ask the owner how changes are verified, then record it in Judgment.")
    if p["ci"]["gates"]:
        w("")
        w(f"CI ({', '.join(p['ci']['systems'])}) runs:")
        for gate in p["ci"]["gates"][:12]:
            w(f"- `{gate}`")
    w("")
    w("## Layout")
    if p["layout"]["top_level"]:
        w("- Top-level: " + ", ".join(f"`{d['dir']}/` ({d['files']})" for d in p["layout"]["top_level"][:10]))
    if p["layout"]["patterns"]:
        w(f"- Structure hints: {', '.join(p['layout']['patterns'])}")
    if p["layout"]["entry_points"]:
        w("- Entry points: " + ", ".join(f"`{e}`" for e in p["layout"]["entry_points"]))
    tests = p["tests"]
    if tests["count"]:
        noun = "file" if tests["count"] == 1 else "files"
        w(f"- Tests: {tests['count']} {noun}, named {' / '.join(tests['naming'])}, kept {tests['location']}")
    else:
        w("- Tests: none found")
    w("")
    w("## Conventions")
    for lang, conv in p["conventions"].items():
        if lang == "_editorconfig":
            if conv:
                w("- EditorConfig: " + ", ".join(f"{k}={v}" for k, v in conv.items()))
            continue
        bits = []
        if "indent" in conv:
            bits.append(f"indent {conv['indent']}")
        if "quotes" in conv:
            bits.append(f"{conv['quotes']} quotes")
        if "semicolons" in conv:
            bits.append("semicolons" if conv["semicolons"] else "no semicolons")
        if "file_naming" in conv:
            bits.append(f"files in {conv['file_naming']}")
        if "line_length_p95" in conv:
            bits.append(f"lines ≤ ~{conv['line_length_p95']} chars (p95)")
        if "comment_ratio" in conv:
            bits.append(f"{round(conv['comment_ratio'] * 100)}% comment lines")
        w(f"- {lang}: {', '.join(bits)}")
    git = p["git"]
    if git.get("repo"):
        w("")
        w("## Git")
        w(f"- Default branch: `{git.get('default_branch')}`")
        if "conventional_commits" in git:
            style = "Conventional Commits" if git["conventional_commits"] >= 0.6 else "free-form subjects"
            w(
                f"- Commit style: {style} ({int(git['conventional_commits'] * 100)}% conventional, median subject {git['subject_length_median']} chars)"
            )
            if git["ticket_refs"] >= 0.3:
                w("- Most commits reference a ticket or issue number")
            w("- Recent: " + " | ".join(f"`{s[:70]}`" for s in git["recent_subjects"][:3]))
        if git.get("hot_paths"):
            w("- Most active paths: " + ", ".join(f"`{h}`" for h in git["hot_paths"][:6]))
    w("")
    w("## Read before changing code")
    if p["agent_docs"]:
        for doc in p["agent_docs"]:
            w(f"- `{doc}`")
    else:
        w("- No contributor or agent docs found.")
    w("")
    w(JUDGMENT_HEADING)
    w("<!-- Written by the agent after reading the code. detect.py keeps this section when it re-runs. -->")
    w("")
    w("### Architecture in one paragraph")
    w("_Not written yet._")
    w("")
    w("### Patterns to copy")
    w("_Not written yet. List file paths that show the house style for each kind of change._")
    w("")
    w("### Invariants and don'ts")
    w("_Not written yet._")
    w("")
    w("### Open questions")
    w("_None yet._")
    return "\n".join(out) + "\n"


def merge_judgment(new_markdown: str, old_markdown: str) -> str:
    if JUDGMENT_HEADING not in old_markdown:
        return new_markdown
    kept = old_markdown.split(JUDGMENT_HEADING, 1)[1]
    return new_markdown.split(JUDGMENT_HEADING, 1)[0] + JUDGMENT_HEADING + kept


def saved_fingerprint(root: Path) -> str | None:
    match = re.search(r"luffy fingerprint=(\w+)", read_text(root / PROFILE_DIR / "profile.md", 4000))
    return match.group(1) if match else None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n", 1)[0])
    parser.add_argument("root", nargs="?", default=".", help="repository root (default: current directory)")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--json", action="store_true", help="print raw facts as JSON")
    mode.add_argument("--write", action="store_true", help=f"write {PROFILE_DIR}/profile.md and profile.json")
    mode.add_argument("--check", action="store_true", help="report whether the saved profile is current")
    args = parser.parse_args(argv)

    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"detect.py: {root} is not a directory", file=sys.stderr)
        return 2

    if args.check:
        saved = saved_fingerprint(root)
        if saved is None:
            print(f"No profile at {PROFILE_DIR}/profile.md. Run: detect.py --write")
            return 2
        global _ROOT
        _ROOT = root
        current = fingerprint(root, set(list_files(root)))
        if saved == current:
            print("Profile is current.")
            return 0
        print("Profile is stale: manifests, tool configs or CI changed since it was written. Run: detect.py --write")
        return 1

    facts = profile(root)
    if args.json:
        json.dump(facts, sys.stdout, indent=2)
        print()
        return 0
    markdown = render_markdown(facts)
    if args.write:
        target = root / PROFILE_DIR
        target.mkdir(exist_ok=True)
        md_path = target / "profile.md"
        if md_path.exists():
            markdown = merge_judgment(markdown, read_text(md_path))
        md_path.write_text(markdown, encoding="utf-8")
        (target / "profile.json").write_text(json.dumps(facts, indent=2) + "\n", encoding="utf-8")
        print(f"Wrote {md_path.relative_to(root)} and {PROFILE_DIR}/profile.json")
        return 0
    sys.stdout.write(markdown)
    return 0


if __name__ == "__main__":
    sys.exit(main())
