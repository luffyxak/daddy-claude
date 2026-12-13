from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
FIXTURES = Path(__file__).resolve().parent / "fixtures"
DETECT = REPO / "skills" / "luffy" / "scripts" / "detect.py"
SLOP = REPO / "skills" / "luffy" / "scripts" / "slop.py"
VALIDATE = REPO / "skills" / "skill-forge" / "scripts" / "validate.py"
HOOKS = REPO / "hooks"


def load_module(path: Path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[path.stem] = module
    spec.loader.exec_module(module)
    return module


def run_script(script: Path, *args: str, stdin: str = "", cwd: Path | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(script), *args],
        input=stdin,
        capture_output=True,
        text=True,
        cwd=cwd,
        check=False,
    )


def hook_event(**tool_input) -> str:
    return json.dumps({"tool_input": tool_input})


@pytest.fixture
def fixture_project(tmp_path):
    """Copy a fixture project out of this repo so git state does not leak into the result."""

    def _copy(name: str) -> Path:
        target = tmp_path / name
        shutil.copytree(FIXTURES / name, target)
        return target

    return _copy


def run_git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, check=True).stdout


@pytest.fixture
def git_repo(tmp_path):
    run_git(tmp_path, "init", "-q", "-b", "main")
    run_git(tmp_path, "config", "user.email", "test@example.com")
    run_git(tmp_path, "config", "user.name", "Test")
    run_git(tmp_path, "config", "commit.gpgsign", "false")
    (tmp_path / "README.md").write_text("# demo\n")
    run_git(tmp_path, "add", ".")
    run_git(tmp_path, "commit", "-qm", "Initial commit")
    return tmp_path
