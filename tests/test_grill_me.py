"""The grill-me skill's question bank and brief."""

import json

from conftest import REPO, run_script

BRIEF = REPO / "skills" / "grill-me" / "scripts" / "brief.py"


def questions(root, *extra):
    result = run_script(BRIEF, "questions", str(root), "--json", *extra)
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)


def test_empty_folder_is_a_new_project(tmp_path):
    data = questions(tmp_path)
    assert data["kinds"] == ["new project"]
    ids = [q["id"] for q in data["questions"]]
    assert ids[0] == "goal.problem"
    assert "constraints.stack" in ids
    assert len(ids) <= 8


def test_questions_follow_the_project_kind(fixture_project):
    data = questions(fixture_project("node-ts"), "--all")
    assert "HTTP/RPC API" in data["kinds"]
    ids = {q["id"] for q in data["questions"]}
    assert "users.callers" in ids
    assert "users.platforms" not in ids


def test_record_and_assume_build_the_brief(tmp_path):
    assert run_script(BRIEF, "record", "goal.problem", "  Track   gym visits ", "--root", str(tmp_path)).returncode == 0
    assert run_script(BRIEF, "assume", "scope.not", "--root", str(tmp_path)).returncode == 0
    brief = (tmp_path / ".luffy" / "brief.md").read_text()
    assert "Answer: Track gym visits" in brief
    assert "Assumed:" in brief
    assert brief.index("## Goal") < brief.index("## Scope")
    remaining = {q["id"] for q in questions(tmp_path, "--all")["questions"]}
    assert "goal.problem" not in remaining
    assert "scope.not" not in remaining


def test_show_without_a_brief_fails(tmp_path):
    result = run_script(BRIEF, "show", str(tmp_path))
    assert result.returncode == 1


def test_empty_answer_is_refused(tmp_path):
    result = run_script(BRIEF, "record", "goal.problem", "   ", "--root", str(tmp_path))
    assert result.returncode != 0
    assert not (tmp_path / ".luffy" / "brief.md").exists()
