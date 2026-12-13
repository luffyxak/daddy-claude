"""The daddy skill's router and repository vetting."""

import datetime as dt

import pytest

from conftest import REPO, load_module, run_script

SCRIPTS = REPO / "skills" / "daddy" / "scripts"
route = load_module(SCRIPTS / "route.py")
vet = load_module(SCRIPTS / "vet_repo.py")


@pytest.mark.parametrize(
    ("request_text", "expected"),
    [
        ("fix the login bug where users get logged out", ["luffy", "debug", "verify"]),
        ("make our checkout faster", ["luffy", "perf"]),
        ("is this ready for production", ["luffy", "test-plan", "security", "launch"]),
        ("dockerize the api and deploy it", ["luffy", "launch"]),
        ("plan all tests for my project and run them", ["luffy", "test-plan"]),
        ("gear 5 build me a saas for invoices", ["gear-5th"]),
        ("run this in gear 3rd", ["gear-3rd"]),
        ("find an mcp server for linear", ["daddy"]),
        ("do a security audit of the payments service", ["luffy", "security"]),
        ("help: what does gear 4 do", ["help"]),
        ("grill me about my app idea", ["grill-me", "plan"]),
        ("CI is red on my PR", ["ci-fix", "verify"]),
        ("is it safe to merge this?", ["blast-radius", "challenge"]),
        ("try three designs for the cache", ["arena"]),
        ("what did I get done this week", ["recall"]),
        ("agents keep importing the db client directly", ["correct"]),
        ("keep fixing until the tests pass", ["loop"]),
        ("unslop the README", ["unslop"]),
        ("remove slop from the generated code", ["deslop"]),
        ("how does auth work here", ["explain"]),
        ("how agent friendly is this repo", ["agent-ready"]),
    ],
)
def test_route_chains(request_text, expected):
    _, chain = route.route(request_text)
    assert chain[: len(expected)] == expected


def test_route_reads_new_skills_from_descriptions(tmp_path):
    skill = tmp_path / "kubernetes-helper"
    skill.mkdir()
    (skill / "SKILL.md").write_text(
        "---\nname: kubernetes-helper\ndescription: Write Helm charts. Use when the user mentions helm charts.\n---\n"
    )
    ranked, chain = route.route("write helm charts for the api", tmp_path)
    assert chain == ["kubernetes-helper"]
    assert ranked[0].skill == "kubernetes-helper"


def test_route_cli_reports_no_match(tmp_path):
    result = run_script(SCRIPTS / "route.py", "--skills-dir", str(tmp_path), "anything")
    assert result.returncode == 1
    assert "No installed skill fits" in result.stdout


NOW = dt.datetime(2026, 12, 1, tzinfo=dt.timezone.utc)


def meta(**overrides):
    base = {
        "full_name": "acme/tool",
        "pushed_at": "2026-11-20T00:00:00Z",
        "stargazers_count": 1200,
        "license": {"spdx_id": "MIT"},
        "open_issues_count": 30,
    }
    return {**base, **overrides}


def test_vet_healthy_repo_is_good():
    verdict = vet.assess(meta(), NOW)
    assert verdict.grade == "good"
    assert not verdict.blockers


@pytest.mark.parametrize(
    ("overrides", "blocker"),
    [({"archived": True}, "archived"), ({"license": None}, "no recognized license")],
)
def test_vet_blockers(overrides, blocker):
    verdict = vet.assess(meta(**overrides), NOW)
    assert verdict.grade == "avoid"
    assert any(blocker in item for item in verdict.blockers)


def test_vet_stale_unknown_repo_is_weak():
    verdict = vet.assess(meta(pushed_at="2022-01-01T00:00:00Z", stargazers_count=3, fork=True), NOW)
    assert verdict.grade == "weak"
