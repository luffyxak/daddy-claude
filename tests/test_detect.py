import json

import pytest

from conftest import DETECT, run_script

CASES = {
    "python-app": {
        "primary": "Python",
        "frameworks": ("python", {"FastAPI", "SQLAlchemy", "pytest"}),
        "commands": {"test": "pytest", "lint": "ruff check ."},
    },
    "node-ts": {
        "primary": "TypeScript",
        "manager": ("javascript", "pnpm"),
        "frameworks": ("javascript", {"Express", "Vitest"}),
        "commands": {"test": "pnpm test", "build": "pnpm build", "lint": "pnpm lint"},
    },
    "go-service": {
        "primary": "Go",
        "frameworks": ("go", {"chi"}),
        "commands": {"test": "go test ./..."},
    },
    "rust-cli": {
        "primary": "Rust",
        "frameworks": ("rust", {"clap"}),
        "commands": {"test": "cargo test", "build": "cargo build"},
    },
    "monorepo": {
        "primary": "TypeScript",
        "manager": ("javascript", "pnpm"),
        "frameworks": ("javascript", {"Next.js", "React", "Fastify"}),
        "commands": {"build": "pnpm build"},
    },
}


def profile_of(root):
    result = run_script(DETECT, str(root), "--json")
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)


@pytest.mark.parametrize("name", sorted(CASES))
def test_profiles_each_stack(fixture_project, name):
    expected = CASES[name]
    facts = profile_of(fixture_project(name))

    assert facts["primary_language"] == expected["primary"]
    if "manager" in expected:
        ecosystem, manager = expected["manager"]
        assert facts["package_managers"][ecosystem] == manager
    ecosystem, frameworks = expected["frameworks"]
    assert frameworks <= set(facts["frameworks"].get(ecosystem, []))
    commands = {c["kind"]: c["command"] for c in facts["commands"]}
    for kind, command in expected["commands"].items():
        assert commands.get(kind) == command


def test_detects_conventions_and_tests(fixture_project):
    facts = profile_of(fixture_project("go-service"))
    assert facts["conventions"]["Go"]["indent"] == "tabs"
    assert facts["tests"]["location"] == "next to the code"
    assert "cmd/api/main.go" in facts["layout"]["entry_points"]

    facts = profile_of(fixture_project("python-app"))
    assert facts["conventions"]["Python"]["indent"] == "4 spaces"
    assert facts["layout"]["src_layout"] is True


def test_detects_workspaces(fixture_project):
    facts = profile_of(fixture_project("monorepo"))
    assert set(facts["workspaces"]["packages"]) == {"packages/api", "packages/web"}


def test_markdown_has_judgment_section(fixture_project):
    result = run_script(DETECT, str(fixture_project("node-ts")))
    assert result.returncode == 0
    assert "## Commands" in result.stdout
    assert "## Judgment" in result.stdout


def test_write_check_and_staleness(fixture_project):
    root = fixture_project("node-ts")
    assert run_script(DETECT, str(root), "--check").returncode == 2

    assert run_script(DETECT, str(root), "--write").returncode == 0
    assert (root / ".luffy" / "profile.md").is_file()
    assert json.loads((root / ".luffy" / "profile.json").read_text())["name"] == "notes-api"
    assert run_script(DETECT, str(root), "--check").returncode == 0

    manifest = root / "package.json"
    manifest.write_text(manifest.read_text().replace('"zod": "^3.23.0"', '"zod": "^3.24.0"'))
    assert run_script(DETECT, str(root), "--check").returncode == 1


def test_rewrite_keeps_human_judgment(fixture_project):
    root = fixture_project("python-app")
    run_script(DETECT, str(root), "--write")
    profile = root / ".luffy" / "profile.md"
    note = "Orders never import from the web layer."
    profile.write_text(profile.read_text() + f"\n{note}\n")

    run_script(DETECT, str(root), "--write")
    assert note in profile.read_text()
