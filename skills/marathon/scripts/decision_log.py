#!/usr/bin/env python3
"""Keep a decision log for a long build, so later sessions know what was decided and why.

Usage:
    decision_log.py add "Use Postgres, not SQLite" --why "need concurrent writes" --rejected "SQLite, DynamoDB"
    decision_log.py add "Drop the CSV export" --why "spec cut it" --kind scope --step 4
    decision_log.py list [--kind KIND]
    decision_log.py show 3

Rows go to .marathon/decisions.tsv (tab-separated, one decision per line) so they diff
cleanly and any tool can read them. A decision is never edited in place: to reverse one,
add a new row that names the old number in --replaces. Standard library only.
"""

from __future__ import annotations

import argparse
import csv
import sys
from datetime import datetime, timezone
from pathlib import Path

LOG = Path(".marathon") / "decisions.tsv"
COLUMNS = ["id", "time", "kind", "step", "decision", "why", "rejected", "replaces"]
KINDS = ("design", "scope", "tooling", "data", "security", "process")


def path_for(root: Path) -> Path:
    return root / LOG


def clean(value: str) -> str:
    """Tabs and newlines would break the row format, so fold them into spaces."""
    return " ".join(value.replace("\t", " ").split())


def read(root: Path) -> list[dict[str, str]]:
    target = path_for(root)
    if not target.is_file():
        return []
    with target.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def add(root: Path, decision: str, why: str, kind: str, step: str, rejected: str, replaces: str) -> dict[str, str]:
    rows = read(root)
    ids = {row["id"] for row in rows}
    if replaces and replaces not in ids:
        raise ValueError(f"no decision {replaces} to replace")
    row = {
        "id": str(len(rows) + 1),
        "time": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
        "kind": kind,
        "step": clean(step),
        "decision": clean(decision),
        "why": clean(why),
        "rejected": clean(rejected),
        "replaces": replaces,
    }
    target = path_for(root)
    target.parent.mkdir(parents=True, exist_ok=True)
    new_file = not target.is_file()
    with target.open("a", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS, delimiter="\t", lineterminator="\n")
        if new_file:
            writer.writeheader()
        writer.writerow(row)
    return row


def replaced_ids(rows: list[dict[str, str]]) -> set[str]:
    return {row["replaces"] for row in rows if row.get("replaces")}


def describe(row: dict[str, str], superseded: set[str]) -> str:
    status = " (replaced)" if row["id"] in superseded else ""
    step = f" step {row['step']}" if row["step"] else ""
    line = f"#{row['id']} [{row['kind']}{step}]{status} {row['decision']}"
    if row["why"]:
        line += f". Why: {row['why']}"
    if row["rejected"]:
        line += f". Rejected: {row['rejected']}"
    if row["replaces"]:
        line += f". Replaces #{row['replaces']}"
    return line


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path("."))
    sub = parser.add_subparsers(dest="command", required=True)
    new = sub.add_parser("add")
    new.add_argument("decision")
    new.add_argument("--why", required=True, help="the reason; a decision without one is not worth logging")
    new.add_argument("--kind", choices=KINDS, default="design")
    new.add_argument("--step", default="", help="the plan step this belongs to")
    new.add_argument("--rejected", default="", help="alternatives considered and dropped")
    new.add_argument("--replaces", default="", help="id of an earlier decision this reverses")
    listing = sub.add_parser("list")
    listing.add_argument("--kind", choices=KINDS)
    listing.add_argument("--all", action="store_true", help="include replaced decisions")
    show = sub.add_parser("show")
    show.add_argument("id")
    args = parser.parse_args(argv)
    root = args.root.resolve()

    if args.command == "add":
        try:
            row = add(root, args.decision, args.why, args.kind, args.step, args.rejected, args.replaces)
        except ValueError as error:
            print(f"decision_log: {error}", file=sys.stderr)
            return 2
        print(f"Logged decision #{row['id']} in {LOG}")
        return 0

    rows = read(root)
    superseded = replaced_ids(rows)
    if args.command == "show":
        match = next((row for row in rows if row["id"] == args.id), None)
        if match is None:
            print(f"No decision #{args.id}.", file=sys.stderr)
            return 1
        print(describe(match, superseded))
        return 0
    shown = [
        row for row in rows if (args.all or row["id"] not in superseded) and (not args.kind or row["kind"] == args.kind)
    ]
    if not shown:
        print("No decisions logged yet.")
        return 0
    for row in shown:
        print(describe(row, superseded))
    return 0


if __name__ == "__main__":
    sys.exit(main())
