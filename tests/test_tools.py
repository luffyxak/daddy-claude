"""Scripts added for recall, agent-ready, marathon's decision log and the loop hook."""

import json

from conftest import HOOKS, REPO, run_git, run_script

RECAP = REPO / "skills" / "recall" / "scripts" / "recap.py"
AGENT_READY = REPO / "skills" / "agent-ready" / "scripts" / "agent_ready.py"
DECISIONS = REPO / "skills" / "marathon" / "scripts" / "decision_log.py"
LOOP = HOOKS / "loop.py"


def test_recap_groups_commits_and_open_branches(git_repo):
    (git_repo / "src" / "api").mkdir(parents=True)
    (git_repo / "src" / "api" / "routes.py").write_text("x = 1\n")
    run_git(git_repo, "add", ".")
    run_git(git_repo, "commit", "-qm", "Add routes")
    run_git(git_repo, "checkout", "-qb", "feature")
    (git_repo / "notes.txt").write_text("wip\n")
    run_git(git_repo, "add", ".")
    run_git(git_repo, "commit", "-qm", "Start feature")
    run_git(git_repo, "checkout", "-q", "main")

    result = run_script(RECAP, "--root", str(git_repo), "--since", "1 day ago", "--json")
    assert result.returncode == 0, result.stderr
    data = json.loads(result.stdout)
    assert data["commit_count"] == 2
    assert ["src/api", 1] in data["areas"]
    assert data["open_branches"][0]["branch"] == "feature"

    text = run_script(RECAP, "--root", str(git_repo), "--since", "1 day ago").stdout
    assert "Add routes" in text
    assert "## Not merged yet" in text


def test_recap_outside_git_fails_cleanly(tmp_path):
    result = run_script(RECAP, "--root", str(tmp_path))
    assert result.returncode == 2


def test_agent_ready_scores_a_bare_and_a_set_up_repo(tmp_path):
    bare = json.loads(run_script(AGENT_READY, str(tmp_path), "--json").stdout)
    assert bare["score"] < 50

    (tmp_path / "AGENTS.md").write_text("# Agents\n")
    (tmp_path / "README.md").write_text("# App\n\n## Setup\n\nnpm install\n")
    (tmp_path / "package.json").write_text(json.dumps({"scripts": {"test": "vitest", "lint": "eslint ."}}))
    (tmp_path / "package-lock.json").write_text("{}")
    (tmp_path / "tsconfig.json").write_text('{"compilerOptions": {"strict": true}}')
    (tmp_path / ".github" / "workflows").mkdir(parents=True)
    (tmp_path / ".github" / "workflows" / "ci.yml").write_text("on: push\n")
    ready = json.loads(run_script(AGENT_READY, str(tmp_path), "--json").stdout)
    assert ready["score"] == 100
    assert run_script(AGENT_READY, str(tmp_path), "--min", "90").returncode == 0


def test_agent_ready_checks_clis(tmp_path):
    (tmp_path / "pyproject.toml").write_text('[project.scripts]\ntool = "tool:main"\n')
    (tmp_path / "tool.py").write_text("import argparse\n")
    checks = {c["id"]: c for c in json.loads(run_script(AGENT_READY, str(tmp_path), "--json").stdout)["checks"]}
    assert checks["cli"]["passed"] is False
    assert run_script(AGENT_READY, str(tmp_path), "--min", "101").returncode == 1


def test_decision_log_add_list_and_replace(tmp_path):
    root = ["--root", str(tmp_path)]
    assert run_script(DECISIONS, *root, "add", "Use Postgres", "--why", "concurrent\twrites").returncode == 0
    assert run_script(DECISIONS, *root, "add", "Use SQLite", "--why", "one user", "--replaces", "1").returncode == 0
    assert run_script(DECISIONS, *root, "add", "x", "--why", "y", "--replaces", "9").returncode == 2
    listing = run_script(DECISIONS, *root, "list").stdout
    assert "Use SQLite" in listing
    assert "Use Postgres" not in listing
    assert "(replaced) Use Postgres" in run_script(DECISIONS, *root, "list", "--all").stdout
    rows = (tmp_path / ".marathon" / "decisions.tsv").read_text().splitlines()
    assert len(rows) == 3
    assert all(len(row.split("\t")) == 8 for row in rows)


def stop_event(root, text):
    transcript = root / "t.jsonl"
    entry = {"type": "assistant", "message": {"role": "assistant", "content": [{"type": "text", "text": text}]}}
    transcript.write_text(json.dumps(entry) + "\n")
    return json.dumps({"cwd": str(root), "transcript_path": str(transcript)})


def test_loop_feeds_the_prompt_back_until_the_promise(tmp_path):
    assert (
        run_script(
            LOOP, "start", "Fix the tests", "--max", "5", "--promise", "ALL GREEN", "--root", str(tmp_path)
        ).returncode
        == 0
    )
    result = run_script(LOOP, stdin=stop_event(tmp_path, "still two failures"))
    decision = json.loads(result.stdout)
    assert decision["decision"] == "block"
    assert "iteration 2 of 5" in decision["reason"]
    assert "Fix the tests" in decision["reason"]

    result = run_script(LOOP, stdin=stop_event(tmp_path, "Done.\n<promise>ALL GREEN</promise>"))
    assert result.stdout == ""
    assert not (tmp_path / ".luffy" / "loop.md").exists()
    assert "promise kept" in (tmp_path / ".luffy" / "loop-done.md").read_text()


def test_loop_stops_at_the_cap(tmp_path):
    run_script(LOOP, "start", "Grind", "--max", "1", "--promise", "DONE", "--root", str(tmp_path))
    result = run_script(LOOP, stdin=stop_event(tmp_path, "not yet"))
    assert result.stdout == ""
    assert "max_iterations" in (tmp_path / ".luffy" / "loop-done.md").read_text()


def test_loop_without_state_or_with_bad_input_does_nothing(tmp_path):
    assert run_script(LOOP, stdin=json.dumps({"cwd": str(tmp_path)})).stdout == ""
    assert run_script(LOOP, stdin="not json").returncode == 0


def test_loop_rejects_unsafe_caps(tmp_path):
    result = run_script(LOOP, "start", "x", "--max", "500", "--promise", "D", "--root", str(tmp_path))
    assert result.returncode == 2
    assert run_script(LOOP, "status", "--root", str(tmp_path)).returncode == 1


def test_session_start_mentions_brief_and_loop(tmp_path):
    (tmp_path / ".luffy").mkdir()
    (tmp_path / ".luffy" / "brief.md").write_text("# Brief\n")
    run_script(LOOP, "start", "Grind", "--max", "3", "--promise", "DONE", "--root", str(tmp_path))
    out = run_script(HOOKS / "session_start.py", stdin=json.dumps({"cwd": str(tmp_path)})).stdout
    assert ".luffy/brief.md" in out
    assert "iteration 1 of 3" in out
