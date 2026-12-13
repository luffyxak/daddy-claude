# Contributing

Thanks for helping. Issues and pull requests are welcome.

## Before you open a pull request

```bash
pip install pytest ruff
python -m pytest -q
ruff check . && ruff format --check .
python skills/skill-forge/scripts/validate.py skills
python skills/luffy/scripts/slop.py --base main
```

## Adding a skill

1. Read `skills/skill-forge/SKILL.md`; it describes what makes a skill trigger and work well.
2. Create `skills/<name>/SKILL.md` with `name` (matching the folder) and a `description` that says what it does and when to use it.
3. Keep the body under 500 lines. Put long detail in `references/` and deterministic steps in `scripts/` (standard library only).
4. Add tests for any script.
5. Add a row to the skills table in `README.md` and to `skills/daddy/references/catalog.md`, and a router intent in `skills/daddy/scripts/route.py` if common requests should reach it.

## Changing Luffy's rules or the slop scanner

Each rule has a stable ID (L1 to L14 in the skill, S/P/F codes in the scanner). Keep IDs stable; retire a rule instead of reusing its ID. Every scanner rule needs one test that fires and one clean example that does not.

## Reporting a security problem

Please do not open a public issue for a vulnerability. Use GitHub's private vulnerability reporting on this repository.
