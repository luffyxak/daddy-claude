"""Checks on the toolkit itself: skills validate, manifests parse, hooks point at real files."""

import json
import re

from conftest import REPO, VALIDATE, run_script


def test_all_skills_validate():
    result = run_script(VALIDATE, str(REPO / "skills"))
    assert result.returncode == 0, result.stdout
    assert "0 error(s), 0 warning(s)" in result.stdout


def test_validator_catches_problems(tmp_path):
    bad = tmp_path / "Bad_Skill"
    bad.mkdir()
    (bad / "SKILL.md").write_text(
        "---\nname: other-name\ndescription: short\n---\nSee [missing](references/nope.md).\n"
    )
    (tmp_path / "no-frontmatter").mkdir()
    (tmp_path / "no-frontmatter" / "SKILL.md").write_text("# Hello\n")
    result = run_script(VALIDATE, str(tmp_path), "--json")
    assert result.returncode == 1
    messages = " ".join(issue["message"] for issue in json.loads(result.stdout)["issues"])
    assert "does not match folder" in messages
    assert "link target does not exist" in messages
    assert "must start with a --- frontmatter block" in messages


def test_manifests():
    plugin = json.loads((REPO / ".claude-plugin" / "plugin.json").read_text())
    market = json.loads((REPO / ".claude-plugin" / "marketplace.json").read_text())
    assert plugin["name"] == "daddy-claude"
    assert re.fullmatch(r"\d+\.\d+\.\d+", plugin["version"])
    assert market["plugins"][0]["name"] == plugin["name"]
    assert market["plugins"][0]["version"] == plugin["version"]


def test_hook_commands_point_at_files():
    hooks = json.loads((REPO / "hooks" / "hooks.json").read_text())["hooks"]
    for groups in hooks.values():
        for group in groups:
            for hook in group["hooks"]:
                match = re.search(r"\$\{CLAUDE_PLUGIN_ROOT\}/([^\"\s]+)", hook["command"])
                assert match, hook["command"]
                assert (REPO / match.group(1)).is_file(), match.group(1)


def test_agents_have_frontmatter():
    agents = sorted((REPO / "agents").glob("*.md"))
    assert agents
    for agent in agents:
        text = agent.read_text()
        assert text.startswith("---\n"), agent.name
        header = text.split("---", 2)[1]
        assert f"name: {agent.stem}" in header
        assert "description:" in header


def test_agent_references_in_skills_exist():
    for skill in (REPO / "skills").glob("*/SKILL.md"):
        for ref in re.findall(r"agents/([a-z-]+)\.md", skill.read_text()):
            assert (REPO / "agents" / f"{ref}.md").is_file(), f"{skill.parent.name} -> {ref}"


def test_catalog_lists_every_skill_and_agent():
    catalog = (REPO / "skills" / "daddy" / "references" / "catalog.md").read_text()
    for skill in (REPO / "skills").iterdir():
        if (skill / "SKILL.md").is_file():
            assert f"`{skill.name}`" in catalog, skill.name
    for agent in (REPO / "agents").glob("*.md"):
        assert f"`{agent.stem}`" in catalog, agent.stem
