"""The help skill's explainer, and that every skill is documented with examples."""

from conftest import REPO, run_script

EXPLAIN = REPO / "skills" / "help" / "scripts" / "explain.py"


def test_every_skill_has_a_group_and_examples():
    result = run_script(EXPLAIN, "--check")
    assert result.returncode == 0, result.stdout


def test_overview_lists_every_skill():
    result = run_script(EXPLAIN)
    assert result.returncode == 0
    for skill in (REPO / "skills").glob("*/SKILL.md"):
        assert f"  {skill.parent.name} " in result.stdout, skill.parent.name
    assert "Hooks (run on their own):" in result.stdout


def test_detail_shows_examples():
    result = run_script(EXPLAIN, "grill-me")
    assert result.returncode == 0
    assert "Try saying:" in result.stdout
    assert "skills/grill-me/SKILL.md" in result.stdout


def test_detail_for_agent_and_hook():
    assert "(agent)" in run_script(EXPLAIN, "critic").stdout
    assert "(hook)" in run_script(EXPLAIN, "guard_bash").stdout
    assert "Its hook:" in run_script(EXPLAIN, "loop").stdout


def test_unknown_name_fails():
    assert run_script(EXPLAIN, "no-such-skill").returncode == 1


def test_ask_uses_the_router():
    result = run_script(EXPLAIN, "--ask", "CI is red on my PR")
    assert result.returncode == 0
    assert result.stdout.startswith("Suggested order: ci-fix")
