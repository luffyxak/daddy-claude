"""The unslop prose scanner."""

import json

import pytest

from conftest import REPO, load_module, run_script

UNSLOP = REPO / "skills" / "unslop" / "scripts" / "unslop.py"
unslop = load_module(UNSLOP)

DASH = chr(0x2014)
LEFT, RIGHT = chr(0x201C), chr(0x201D)


def rules(text):
    return {f.rule for f in unslop.scan_text(text)}


@pytest.mark.parametrize(
    ("text", "rule"),
    [
        ("We delve into the tapestry of options.", "U01"),
        ("The module serves as the entry point.", "U02"),
        ("It is not just fast but also safe.", "U03"),
        (f"Fast{DASH}and safe.", "U04"),
        ("Fast - and safe.", "U04"),
        ("I hope this helps!", "U05"),
        ("We utilize a cache.", "U10"),
        ("## Getting Started With The Tool", "U16"),
        ("- **Speed:** Speed matters here.", "U17"),
        ("## Install \U0001f680", "U15"),
    ],
)
def test_rules_fire(text, rule):
    assert rule in rules(text)


@pytest.mark.parametrize(
    "text",
    [
        "Run `make test` before you push.",
        "The CLI writes the config to ~/.config/tool.",
        "## Getting started",
        "```\nwe delve - into code\n```",
        "We delve into it. <!-- unslop: ignore -->",
        "<!-- unslop: off -->\nWe delve into it.\n<!-- unslop: on -->",
        "See [the guide](docs/a-b - c.md).",
        "Use the well-known x-ray tool.",
    ],
)
def test_plain_text_is_clean(text):
    assert not [f for f in unslop.scan_text(text) if f.level == "warn"]


def test_fix_only_touches_safe_patterns():
    text = f"We utilize it in order to ship {LEFT}today{RIGHT}. We delve too."
    fixed = unslop.fix_text(text)
    assert fixed == 'We use it to ship "today". We delve too.'


def test_cli_exit_codes_and_json(tmp_path):
    good = tmp_path / "good.md"
    good.write_text("# Notes\n\nRun the tests first.\n")
    bad = tmp_path / "bad.md"
    bad.write_text("This robust tool is a game changer.\n")
    assert run_script(UNSLOP, str(good)).returncode == 0
    result = run_script(UNSLOP, str(bad), "--json")
    assert result.returncode == 1
    assert json.loads(result.stdout)[0]["rule"] == "U01"


def test_repository_prose_has_no_warnings():
    targets = [str(REPO / "README.md"), str(REPO / "docs"), str(REPO / "agents")]
    targets += [str(p) for p in (REPO / "skills").glob("*/SKILL.md")]
    targets += [str(p) for p in (REPO / "skills").glob("*/references/*.md")]
    result = run_script(UNSLOP, *targets, "--min-level", "warn")
    assert result.returncode == 0, result.stdout
