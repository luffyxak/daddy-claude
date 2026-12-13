"""Per-project planning scripts: test plan, security checks, launch readiness and lessons."""

import json

import pytest

from conftest import REPO, load_module, run_git, run_script

PLAN_TESTS = REPO / "skills" / "test-plan" / "scripts" / "plan_tests.py"
CHECKS = REPO / "skills" / "security" / "scripts" / "checks.py"
READY = REPO / "skills" / "launch" / "scripts" / "ready.py"
LEARN = REPO / "skills" / "luffy" / "scripts" / "learn.py"


def layers_for(project):
    result = run_script(PLAN_TESTS, str(project), "--json")
    assert result.returncode == 0, result.stderr
    data = json.loads(result.stdout)
    return data["kinds"], {layer["name"]: layer for layer in data["layers"]}


def test_test_plan_for_an_api(fixture_project):
    kinds, layers = layers_for(fixture_project("node-ts"))
    assert "HTTP/RPC API" in kinds
    assert layers["Authorization"]["priority"] == "must"
    assert layers["Unit"]["tool"] == "Vitest"
    assert layers["Unit"]["existing"] is True
    assert "Load" in layers


def test_test_plan_for_a_cli(fixture_project):
    kinds, layers = layers_for(fixture_project("rust-cli"))
    assert kinds == ["CLI"]
    assert "CLI golden tests" in layers
    assert "End-to-end" not in layers
    assert "Authorization" not in layers


def test_test_plan_write_keeps_existing(fixture_project):
    project = fixture_project("python-app")
    first = run_script(PLAN_TESTS, str(project), "--write")
    assert first.returncode == 0
    plan = project / "docs" / "testing" / "test-plan.md"
    assert "| Unit | must |" in plan.read_text()
    plan.write_text("edited by hand\n")
    second = run_script(PLAN_TESTS, str(project), "--write")
    assert second.returncode == 1
    assert plan.read_text() == "edited by hand\n"


def test_security_plan_matches_lockfiles(fixture_project):
    result = run_script(CHECKS, str(fixture_project("node-ts")), "--json")
    names = [check["name"] for check in json.loads(result.stdout)["checks"]]
    assert "pnpm audit" in names
    assert "gitleaks" in names
    assert "pip-audit" not in names


def test_security_secret_scan_finds_committed_secrets(git_repo):
    key = "AKIA" + "ABCDEFGHIJKLMNOP"
    (git_repo / "config.py").write_text(f'AWS_KEY = "{key}"\nTOKEN = "changeme-placeholder"\n')
    (git_repo / ".env").write_text("DB=postgres://user:pw@host/db\n")
    run_git(git_repo, "add", ".")
    checks = load_module(CHECKS)
    hits = checks.scan_secrets(git_repo)
    assert any("config.py:1" in hit and "AWS" in hit for hit in hits)
    assert any(".env: environment file is committed" in hit for hit in hits)
    assert not any("config.py:2" in hit for hit in hits)


def scorecard(project):
    result = run_script(READY, str(project), "--json")
    return result.returncode, {item["check"]: item for item in json.loads(result.stdout)}


def test_ready_fails_on_committed_env_and_debug(git_repo):
    (git_repo / ".env").write_text("SECRET=x\n")
    (git_repo / "settings.py").write_text("DEBUG = True\n")
    run_git(git_repo, "add", ".")
    code, checks = scorecard(git_repo)
    assert code == 1
    assert checks["No .env committed"]["status"] == "fail"
    assert checks["Debug off (Django DEBUG = True)"]["status"] == "fail"


def test_ready_reads_container_and_health(git_repo):
    (git_repo / "Dockerfile").write_text("FROM python:3.12-slim\nUSER app\nCMD python app.py\n")
    (git_repo / ".dockerignore").write_text(".git\n.env\n")
    (git_repo / ".gitignore").write_text(".env\n")
    (git_repo / "app.py").write_text(
        'from flask import Flask\napp = Flask(__name__)\n@app.get("/health")\ndef health():\n    return "ok"\n'
    )
    code, checks = scorecard(git_repo)
    assert code == 0
    assert checks["Base image pinned"]["status"] == "pass"
    assert checks["Container runs as non-root"]["status"] == "pass"
    assert checks["Health check"]["status"] == "pass"


def test_ready_warns_on_floating_image_and_missing_health(git_repo):
    (git_repo / "Dockerfile").write_text("FROM node:latest\nCMD node server.js\n")
    (git_repo / "server.js").write_text("const app = express()\napp.listen(3000)\n")
    _, checks = scorecard(git_repo)
    assert checks["Base image pinned"]["status"] == "warn"
    assert checks["Container runs as non-root"]["status"] == "warn"
    assert checks["Health check"]["status"] == "warn"


@pytest.fixture
def learn(tmp_path):
    def _run(*args):
        return run_script(LEARN, "--root", str(tmp_path), *args)

    return _run


def test_learn_dedupes_and_counts(learn, tmp_path):
    assert learn("add", "Run migrations with make db-migrate", "--kind", "command").stdout.startswith("Added")
    assert "bumped" in learn("add", "run migrations with make db-migrate.", "--kind", "command").stdout
    learn("add", "Set TZ=UTC before running snapshot tests", "--kind", "gotcha")
    listed = learn("list").stdout.splitlines()
    assert len(listed) == 2
    assert "(seen 2," in listed[0]
    assert learn("list", "--kind", "gotcha").stdout.count("\n") == 1


def test_learn_prune_keeps_most_seen(learn, tmp_path):
    module = load_module(LEARN)
    lessons = [module.Lesson("do", f"lesson number {i}", seen=i % 3 + 1, last="2026-01-01") for i in range(9)]
    module.save(tmp_path, lessons)
    assert learn("prune", "--max", "3").stdout.strip() == "Kept 3 of 9."
    assert all("(seen 3," in line for line in learn("list").stdout.splitlines())


def test_learn_rejects_empty_lesson(learn):
    assert learn("add", "  ").returncode != 0
