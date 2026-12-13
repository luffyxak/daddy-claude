#!/usr/bin/env python3
"""Score the health of a GitHub repository before recommending or using it.

Usage:
    vet_repo.py owner/repo [owner/repo ...]
    vet_repo.py --json owner/repo

Reads public metadata from the GitHub REST API (through `gh api` when the GitHub CLI is
signed in, otherwise anonymously, which GitHub limits to 60 requests an hour). It never
clones, installs or runs anything from the repository.
Standard library only.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass, field

PERMISSIVE = {"MIT", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "ISC", "0BSD", "Unlicense", "MPL-2.0", "Zlib"}
COPYLEFT = {"GPL-2.0", "GPL-3.0", "AGPL-3.0", "LGPL-2.1", "LGPL-3.0"}


@dataclass
class Verdict:
    repo: str
    score: int
    grade: str
    notes: list[str] = field(default_factory=list)
    blockers: list[str] = field(default_factory=list)


def fetch(path: str) -> dict:
    if shutil.which("gh"):
        result = subprocess.run(["gh", "api", path], capture_output=True, text=True, check=False)
        if result.returncode == 0:
            return json.loads(result.stdout)
    request = urllib.request.Request(
        f"https://api.github.com/{path}",
        headers={"Accept": "application/vnd.github+json", "User-Agent": "daddy-claude-vet"},
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.load(response)


def assess(meta: dict, now: dt.datetime | None = None) -> Verdict:
    """Turn repository metadata into a score out of 100 with reasons."""
    now = now or dt.datetime.now(dt.timezone.utc)
    verdict = Verdict(meta.get("full_name", "?"), 50, "")

    def add(points: int, note: str) -> None:
        verdict.score += points
        verdict.notes.append(f"{'+' if points >= 0 else ''}{points} {note}")

    if meta.get("archived"):
        verdict.blockers.append("archived: no longer maintained")
    if meta.get("disabled"):
        verdict.blockers.append("disabled on GitHub")

    pushed = meta.get("pushed_at")
    if pushed:
        age_days = (now - dt.datetime.fromisoformat(pushed.replace("Z", "+00:00"))).days
        if age_days <= 90:
            add(20, f"active: last push {age_days} days ago")
        elif age_days <= 365:
            add(8, f"last push {age_days} days ago")
        elif age_days <= 730:
            add(-10, f"quiet: last push {age_days} days ago")
        else:
            add(-25, f"stale: last push {age_days} days ago")

    stars = meta.get("stargazers_count", 0)
    if stars >= 5000:
        add(15, f"{stars} stars")
    elif stars >= 500:
        add(10, f"{stars} stars")
    elif stars >= 50:
        add(4, f"{stars} stars")
    else:
        add(-5, f"only {stars} stars: little outside use")

    license_id = (meta.get("license") or {}).get("spdx_id") or "NOASSERTION"
    if license_id in PERMISSIVE:
        add(10, f"license {license_id}")
    elif license_id in COPYLEFT:
        add(0, f"license {license_id}: copyleft, check it fits the project before reusing code")
    elif license_id in {"NOASSERTION", "NONE"}:
        verdict.blockers.append("no recognized license: reusing its code is not permitted by default")
    else:
        add(-5, f"license {license_id}: read the terms before reusing anything")

    if meta.get("fork"):
        add(-10, "a fork: prefer the upstream project unless the fork is the maintained one")

    issues = meta.get("open_issues_count", 0)
    if stars and issues > max(200, stars // 5):
        add(-5, f"{issues} open issues relative to its size")

    verdict.score = max(0, min(100, verdict.score))
    verdict.grade = (
        "avoid" if verdict.blockers else "good" if verdict.score >= 75 else "ok" if verdict.score >= 55 else "weak"
    )
    return verdict


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("repos", nargs="+", help="owner/repo")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    verdicts = []
    for repo in args.repos:
        repo = repo.removeprefix("https://github.com/").strip("/")
        try:
            verdicts.append(assess(fetch(f"repos/{repo}")))
        except (urllib.error.URLError, json.JSONDecodeError, OSError) as error:
            verdicts.append(Verdict(repo, 0, "unknown", blockers=[f"could not read metadata: {error}"]))

    if args.json:
        print(json.dumps([asdict(v) for v in verdicts], indent=2))
    else:
        for v in verdicts:
            print(f"{v.repo}: {v.grade} ({v.score}/100)")
            for line in v.blockers:
                print(f"  BLOCKER {line}")
            for line in v.notes:
                print(f"  {line}")
    return 0 if all(v.grade in {"good", "ok"} for v in verdicts) else 1


if __name__ == "__main__":
    sys.exit(main())
