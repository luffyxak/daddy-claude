import json

import pytest

from conftest import SLOP, hook_event, run_git, run_script


def findings_for(tmp_path, name, text, *extra):
    path = tmp_path / name
    path.write_text(text)
    result = run_script(SLOP, str(path), "--json", "--min-level", "info", *extra)
    return {f["rule"] for f in json.loads(result.stdout)}, result.returncode


@pytest.mark.parametrize(
    "name, text, rule",
    [
        ("a.js", "function f() {\n  debugger;\n}\n", "S001"),
        ("a.py", "def f():\n    breakpoint()\n", "S002"),  # slop: ignore
        ("a.ts", "console.log('here')\n", "S004"),
        ("a.py", "def f():\n    # ... existing code unchanged ...\n    return 1\n", "S010"),  # slop: ignore
        ("a.py", "def f():\n    raise NotImplementedError\n", "S011"),  # slop: ignore
        ("a.py", "def f():\n    # your code here\n    return None\n", "S012"),  # slop: ignore
        ("a.py", "# Added a check for empty carts\nx = 1\n", "S020"),
        ("a.ts", "// This function returns the total\nexport const total = 1\n", "S021"),
        ("a.go", "// Robust and seamless retry handling\nfunc retry() {}\n", "S022"),
        ("a.py", "# TODO fix later\nx = 1\n", "S024"),
        ("a.py", "def handle_stuff():\n    return 1\n", "S030"),
        ("a.py", "def parse_v2(text):\n    return text\n", "S031"),
        ("a.py", "try:\n    run()\nexcept Exception: pass\n", "S040"),
        ("a.py", "try:\n    run()\nexcept ValueError:\n    pass\n", "S040"),
        ("a.ts", "try { run() } catch (e) {}\n", "S041"),
        ("a.ts", "try {\n  run()\n} catch (e) {\n}\n", "S041"),
        ("a.py", "try:\n    run()\nexcept:\n    raise\n", "S042"),
        ("a.ts", "export function f(x: any) {\n  return x\n}\n", "S043"),
        ("a.ts", "// @ts-ignore\nconst x = 1\n", "S044"),  # slop: ignore
        ("a.go", "func f() {\n\t_ = err\n}\n", "S045"),
        ("a.py", "KEY = 'AKIA" + "ABCDEFGHIJKLMNOP'\n", "S051"),
        ("a.py", "# if x:\n#     run(x)\n# return x\nvalue = 1\n", "S060"),
        ("README.md", "A seamless way to work.\n", "P001"),
        ("README.md", "It is 100x faster than the rest.\n", "P003"),
    ],
)
def test_rule_fires(tmp_path, name, text, rule):
    rules, code = findings_for(tmp_path, name, text)
    assert rule in rules
    assert code == 1


@pytest.mark.parametrize(
    "name, text",
    [
        (
            "a.py",
            "def total(items):\n    # Prices are stored in cents to avoid float rounding.\n    return sum(i.price for i in items)\n",
        ),
        ("a.ts", "export function add(a: number, b: number): number {\n  return a + b\n}\n"),
        ("a.py", "try:\n    run()\nexcept ValueError as error:\n    log.warning('bad input: %s', error)\n"),
        ("a.py", "# TODO(ak): drop after the v3 migration\nx = 1\n"),
        ("a.py", "# TODO: ABC-123 remove the shim\nx = 1\n"),
        ("a.go", "func f() error {\n\tif err != nil {\n\t\treturn err\n\t}\n\treturn nil\n}\n"),
        ("README.md", "Run the tests:\n\n```\nconsole.log('seamless')\n```\n"),
    ],
)
def test_clean_code_passes(tmp_path, name, text):
    rules, code = findings_for(tmp_path, name, text)
    assert rules == set()
    assert code == 0


def test_ignore_marker(tmp_path):
    rules, _ = findings_for(tmp_path, "a.ts", "console.log('boot')  // slop: ignore\n")
    assert rules == set()


def test_unknown_extension_is_skipped(tmp_path):
    rules, code = findings_for(tmp_path, "data.csv", "debugger;\n")
    assert rules == set() and code == 0


def test_hook_blocks_with_feedback(tmp_path):
    path = tmp_path / "service.py"
    text = "def load():\n    try:\n        read()\n    except:\n        pass\n"
    path.write_text(text)
    result = run_script(SLOP, "--hook", stdin=hook_event(file_path=str(path), content=text))
    assert result.returncode == 2
    assert "S040" in result.stderr
    assert f"{path}:4" in result.stderr


def test_hook_passes_clean_edit_and_bad_input(tmp_path):
    path = tmp_path / "ok.py"
    path.write_text("x = 1\n")
    assert run_script(SLOP, "--hook", stdin=hook_event(file_path=str(path), new_string="x = 1")).returncode == 0
    assert run_script(SLOP, "--hook", stdin="not json").returncode == 0
    assert run_script(SLOP, "--hook", stdin="{}").returncode == 0


def test_hook_can_be_disabled(tmp_path, monkeypatch):
    path = tmp_path / "a.ts"
    path.write_text("debugger;\n")
    monkeypatch.setenv("DADDY_SLOP", "off")
    assert run_script(SLOP, "--hook", stdin=hook_event(file_path=str(path), content="debugger;")).returncode == 0


def test_diff_mode_only_reports_added_lines(git_repo):
    old = git_repo / "app.ts"
    old.write_text("console.log('old line')\n")
    run_git(git_repo, "add", ".")
    run_git(git_repo, "commit", "-qm", "Add app")

    old.write_text("console.log('old line')\nexport const ready = true\ndebugger;\n")
    (git_repo / "SUMMARY.md").write_text("Notes\n")
    result = run_script(SLOP, "--json", cwd=git_repo)
    found = json.loads(result.stdout)
    assert {(f["path"], f["rule"]) for f in found} == {("app.ts", "S001"), ("SUMMARY.md", "F001")}
    assert all(f["line"] != 1 for f in found if f["path"] == "app.ts")


def test_base_mode(git_repo):
    run_git(git_repo, "checkout", "-qb", "feature")
    (git_repo / "util.py").write_text("def do_stuff():\n    return 1\n")
    run_git(git_repo, "add", ".")
    run_git(git_repo, "commit", "-qm", "Add util")
    result = run_script(SLOP, "--base", "main", "--json", cwd=git_repo)
    assert {f["rule"] for f in json.loads(result.stdout)} == {"S030"}
