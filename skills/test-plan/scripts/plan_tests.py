#!/usr/bin/env python3
"""Draft a test plan for a project from its Luffy profile.

Usage:
    plan_tests.py [ROOT]            # print the draft plan as Markdown
    plan_tests.py [ROOT] --json     # the same decisions as JSON
    plan_tests.py [ROOT] --write    # save docs/testing/test-plan.md (kept if it exists, unless --force)

It decides which kinds of test the project needs (unit, integration, end-to-end, contract,
accessibility, load and so on) from what the project is, and recommends tools the project
already uses before suggesting new ones. The agent then adds the risk-ranked scenarios.
Standard library only; needs the luffy skill next to this one or an existing .luffy/profile.json.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

UI = {
    "React",
    "Next.js",
    "Vue",
    "Nuxt",
    "Svelte",
    "SvelteKit",
    "Angular",
    "Solid",
    "Astro",
    "Remix",
    "Electron",
    "Tauri",
}
API = {
    "Express", "Fastify", "NestJS", "Hono", "Koa", "tRPC", "GraphQL", "Django", "Flask", "FastAPI", "Starlette",
    "aiohttp", "Gin", "Echo", "Fiber", "chi", "gRPC", "Axum", "Actix Web", "Rocket", "Rails", "Sinatra",
    "Laravel", "Symfony", "Spring Boot", "Phoenix",
}  # fmt: skip
DB = {
    "Prisma",
    "Drizzle",
    "TypeORM",
    "Mongoose",
    "SQLAlchemy",
    "Alembic",
    "Django",
    "GORM",
    "ent",
    "Diesel",
    "SQLx",
    "Rails",
    "Laravel",
}
MIGRATIONS = {"Prisma", "Drizzle", "TypeORM", "Alembic", "Django", "Diesel", "SQLx", "Rails", "Laravel", "ent"}
CLI = {"Click", "Typer", "Cobra", "clap"}
MOBILE = {"React Native", "Expo", "Flutter"}
DATA = {"pandas", "Polars", "NumPy", "PyTorch", "TensorFlow", "JAX", "scikit-learn"}
LLM = {"LangChain", "Anthropic SDK", "OpenAI SDK"}
WORKER = {"Celery", "Sidekiq"}

UNIT_TOOL = {
    "Python": "pytest", "JavaScript": "Vitest", "TypeScript": "Vitest", "Go": "go test", "Rust": "cargo test",
    "Ruby": "RSpec", "PHP": "PHPUnit", "Java": "JUnit 5", "Kotlin": "JUnit 5", "C#": "xUnit", "Dart": "flutter_test",
    "Swift": "XCTest", "Elixir": "ExUnit",
}  # fmt: skip
PROPERTY_TOOL = {
    "Python": "Hypothesis",
    "JavaScript": "fast-check",
    "TypeScript": "fast-check",
    "Go": "rapid",
    "Rust": "proptest",
    "Elixir": "StreamData",
}
BENCH_TOOL = {
    "Python": "pytest-benchmark",
    "JavaScript": "vitest bench",
    "TypeScript": "vitest bench",
    "Go": "go test -bench",
    "Rust": "criterion",
}
MUTATION_TOOL = {
    "Python": "mutmut",
    "JavaScript": "Stryker",
    "TypeScript": "Stryker",
    "Rust": "cargo-mutants",
    "Java": "PIT",
    "Kotlin": "PIT",
}


@dataclass
class Layer:
    name: str
    priority: str  # must, should, could
    why: str
    tool: str
    existing: bool


def load_profile(root: Path) -> dict:
    """Prefer a fresh profile from the luffy skill; fall back to a saved one.

    Each skill installs on its own, so this small loader is repeated in the scripts that need it.
    """
    detect = Path(__file__).resolve().parents[2] / "luffy" / "scripts" / "detect.py"
    if detect.is_file():
        spec = importlib.util.spec_from_file_location("luffy_detect", detect)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module.profile(root)
    saved = root / ".luffy" / "profile.json"
    if saved.is_file():
        return json.loads(saved.read_text(encoding="utf-8"))
    raise SystemExit("No Luffy profile found. Install the luffy skill next to this one, or run it first.")


def features(facts: dict) -> set[str]:
    found: set[str] = set()
    for names in facts.get("frameworks", {}).values():
        found.update(names)
    return found


def kinds_of(facts: dict, libs: set[str]) -> list[str]:
    kinds = []
    if libs & UI:
        kinds.append("web UI")
    if libs & API:
        kinds.append("HTTP/RPC API")
    if libs & MOBILE:
        kinds.append("mobile app")
    if libs & CLI or any(e.startswith("cmd/") for e in facts.get("layout", {}).get("entry_points", [])):
        kinds.append("CLI")
    if libs & WORKER:
        kinds.append("background jobs")
    if libs & DATA:
        kinds.append("data / ML")
    if libs & LLM:
        kinds.append("LLM features")
    if not kinds:
        kinds.append("library or tool")
    return kinds


def plan(facts: dict) -> list[Layer]:
    libs = features(facts)
    language = facts.get("primary_language") or "unknown"
    kinds = kinds_of(facts, libs)
    commands = {c["kind"] for c in facts.get("commands", [])}
    has_tests = facts.get("tests", {}).get("count", 0) > 0

    def pick(table: dict[str, str], default: str) -> str:
        return table.get(language, default)

    unit_existing = next(
        (t for t in ("Vitest", "Jest", "Mocha", "pytest", "RSpec", "Minitest", "PHPUnit", "Pest") if t in libs), None
    )
    layers = [
        Layer(
            "Static checks",
            "must",
            "cheapest bugs to catch: types, lint, formatting",
            ", ".join(sorted(commands & {"lint", "typecheck", "format"}))
            or "add the ecosystem's linter and type checker",
            bool(commands & {"lint", "typecheck"}),
        ),
        Layer(
            "Unit",
            "must",
            "fast checks of logic and edge cases in isolation",
            unit_existing or pick(UNIT_TOOL, "the ecosystem's standard runner"),
            has_tests,
        ),
    ]

    if libs & (API | DB | WORKER):
        layers.append(
            Layer(
                "Integration",
                "must",
                "real database, queue and HTTP layer wired together; mocks hide most production bugs here",
                "test containers or a disposable database with the unit runner",
                False,
            )
        )
    if libs & MIGRATIONS:
        layers.append(
            Layer(
                "Migrations",
                "should",
                "migrations apply and roll back on a copy of the schema",
                "run migrate up, down, up in CI against an empty database",
                False,
            )
        )
    if libs & API:
        layers.append(
            Layer(
                "API contract",
                "should",
                "responses match the published schema; clients do not break when the server changes",
                "Schemathesis or Dredd for OpenAPI, Pact between services",
                False,
            )
        )
        layers.append(
            Layer(
                "Authorization",
                "must",
                "every route enforces who may call it; the most common serious web bug",
                "table-driven tests: each role against each protected route",
                False,
            )
        )
    if libs & UI:
        component = "Testing Library" if "Testing Library" in libs else "Testing Library with the unit runner"
        layers.append(
            Layer(
                "Component",
                "should",
                "UI pieces render and respond to input correctly",
                component,
                "Testing Library" in libs,
            )
        )
        e2e = next((t for t in ("Playwright", "Cypress") if t in libs), None)
        layers.append(
            Layer(
                "End-to-end",
                "must",
                "the main user journeys work in a real browser",
                e2e or "Playwright",
                e2e is not None,
            )
        )
        layers.append(
            Layer(
                "Accessibility",
                "should",
                "keyboard use, labels and contrast meet WCAG AA",
                "axe-core through the end-to-end runner",
                False,
            )
        )
        layers.append(
            Layer(
                "Visual regression",
                "could",
                "catch layout breaks that functional tests miss",
                "Playwright screenshots or Storybook snapshots",
                "Storybook" in libs,
            )
        )
    elif libs & API:
        layers.append(
            Layer(
                "End-to-end",
                "should",
                "the main API journeys work against a running server",
                "HTTP calls against a started instance in CI",
                False,
            )
        )
    if libs & MOBILE:
        layers.append(
            Layer(
                "Device / UI flows",
                "must",
                "core flows on real device sizes and OS versions",
                "Maestro or Detox (React Native), integration_test (Flutter)",
                False,
            )
        )
    if "CLI" in kinds:
        layers.append(
            Layer(
                "CLI golden tests",
                "should",
                "commands, exit codes and output stay stable for scripts that depend on them",
                "run the binary on fixtures and compare to saved output",
                False,
            )
        )
    if libs & DATA:
        layers.append(
            Layer(
                "Data validation",
                "must",
                "inputs and outputs keep their shape, ranges and null rules",
                "pandera, Great Expectations or plain assertions on fixtures",
                False,
            )
        )
    if libs & LLM:
        layers.append(
            Layer(
                "LLM evals",
                "should",
                "prompts keep producing acceptable answers as models and prompts change",
                "a fixed eval set scored in CI, with recorded responses for unit tests",
                False,
            )
        )
    if language in PROPERTY_TOOL and ("library or tool" in kinds or libs & DATA):
        layers.append(
            Layer(
                "Property-based",
                "should",
                "generated inputs find edge cases nobody thought to write",
                PROPERTY_TOOL[language],
                "Hypothesis" in libs,
            )
        )
    if libs & API:
        layers.append(Layer("Load", "should", "latency and error rate under expected peak traffic", "k6", False))
    elif language in BENCH_TOOL:
        layers.append(
            Layer("Benchmarks", "could", "catch performance regressions on hot paths", BENCH_TOOL[language], False)
        )
    layers.append(
        Layer(
            "Security",
            "must",
            "known-vulnerable dependencies, committed secrets, injection and authorization",
            "the security skill's check plan",
            False,
        )
    )
    layers.append(
        Layer(
            "Smoke after deploy",
            "should" if libs & (API | UI) else "could",
            "the deployed build starts and its health check passes",
            "a script hitting the health endpoint",
            False,
        )
    )
    if language in MUTATION_TOOL:
        layers.append(
            Layer(
                "Mutation",
                "could",
                "shows whether tests would notice a broken line in critical modules",
                MUTATION_TOOL[language],
                False,
            )
        )
    return layers


def render(facts: dict, layers: list[Layer]) -> str:
    libs = features(facts)
    lines = [
        f"# Test plan: {facts.get('name', 'project')}",
        "",
        f"Project: {', '.join(kinds_of(facts, libs))}; primary language {facts.get('primary_language') or 'unknown'}.",
        f"Existing tests: {facts.get('tests', {}).get('count', 0)} files"
        + (f", kept {facts['tests']['location']}" if facts.get("tests", {}).get("location") else "")
        + ".",
        "",
        "## Layers",
        "",
        "| Layer | Priority | Why | Tool | Already in place |",
        "|---|---|---|---|---|",
    ]
    for layer in layers:
        lines.append(
            f"| {layer.name} | {layer.priority} | {layer.why} | {layer.tool} | {'yes' if layer.existing else 'no'} |"
        )
    lines += [
        "",
        "## Risk-ranked scenarios",
        "",
        "_Filled in by the agent: the flows that would hurt most if broken, each with the layer that covers it._",
        "",
        "| # | Scenario | Risk if broken | Layer | Test location | Status |",
        "|---|---|---|---|---|---|",
        "",
        "## How to run",
        "",
    ]
    for command in facts.get("commands", []):
        if command["kind"] in {"test", "lint", "typecheck", "format"}:
            lines.append(f"- {command['kind']}: `{command['command']}`")
    lines += [
        "",
        "## Results",
        "",
        "_Filled in after the run: what passed, what failed, what was not run and why._",
        "",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("root", nargs="?", default=".")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--json", action="store_true")
    mode.add_argument("--write", action="store_true")
    parser.add_argument("--force", action="store_true", help="overwrite an existing plan with --write")
    args = parser.parse_args(argv)

    root = Path(args.root).resolve()
    facts = load_profile(root)
    layers = plan(facts)
    if args.json:
        print(json.dumps({"kinds": kinds_of(facts, features(facts)), "layers": [asdict(x) for x in layers]}, indent=2))
        return 0
    markdown = render(facts, layers)
    if args.write:
        target = root / "docs" / "testing" / "test-plan.md"
        if target.exists() and not args.force:
            print(f"{target.relative_to(root)} exists; edit it, or pass --force to replace it.")
            return 1
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(markdown, encoding="utf-8")
        print(f"Wrote {target.relative_to(root)}")
        return 0
    sys.stdout.write(markdown)
    return 0


if __name__ == "__main__":
    sys.exit(main())
