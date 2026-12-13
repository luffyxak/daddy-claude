#!/usr/bin/env python3
"""Flag the patterns that make prose read as machine-written.

Usage:
    unslop.py README.md docs/          # scan files and folders (.md, .mdx, .rst, .txt)
    unslop.py --stdin < draft.md       # scan text from stdin
    unslop.py --json FILE              # machine-readable findings
    unslop.py --fix FILE               # apply the safe mechanical fixes in place, then report the rest
    unslop.py --min-level warn FILE    # hide info findings

Rule ids (U01 to U18) match the table in the unslop skill. Fenced code, inline code and
links' targets are skipped. Silence one line with `<!-- unslop: ignore -->`, or a block
between `<!-- unslop: off -->` and `<!-- unslop: on -->`. Exits 1 when a warn-level finding
remains. Standard library only.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

PROSE_EXTS = {".md", ".mdx", ".rst", ".txt"}
LEVELS = {"info": 1, "warn": 2}
LONG_SENTENCE = 38
SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "dist", "build", "__pycache__"}


@dataclass
class Rule:
    id: str
    level: str
    message: str
    pattern: re.Pattern


@dataclass
class Finding:
    path: str
    line: int
    rule: str
    level: str
    message: str
    text: str


def r(pattern: str) -> re.Pattern:
    return re.compile(pattern, re.I)


AI_WORDS = (
    r"delve[sd]?|delving|crucial(ly)?|pivotal|showcas\w+|testament|underscor\w+|foster(s|ed|ing)?|vibrant|"
    r"tapestry|realm|embark\w*|seamless(ly)?|robust(ness)?|cutting[- ]edge|state[- ]of[- ]the[- ]art|"
    r"game[- ]chang\w+|unleash\w*|supercharg\w+|elevat(e|es|ed|ing) (your|the)|unlock(s|ing)? (the )?(full |true )?potential|"
    r"meticulous(ly)?|intricate|bustling|commendable|paramount|holistic|synerg\w+|transformative|revolutioni[sz]\w+"
)  # fmt: skip

RULES: tuple[Rule, ...] = (
    Rule("U01", "warn", "AI vocabulary; use the plain word or say what it does", r(rf"\b({AI_WORDS})\b")),
    Rule(
        "U02", "warn", "inflated verb; say 'is' or 'has'", r(r"\b(serves|serve|served|stands|stood) as\b|\bboasts?\b")
    ),
    Rule(
        "U03",
        "warn",
        "not-X-but-Y framing; state the point",
        r(r"\bnot (just|only|merely|simply)\b[^.?!]{0,80}\bbut\b"),
    ),
    Rule(
        "U04",
        "warn",
        "dash used as punctuation; use a period or a comma",
        re.compile(r"\u2014|\u2013|(?<=\w) - (?=\w)"),
    ),
    Rule(
        "U05",
        "warn",
        "chatbot phrase; cut it",
        r(
            r"\b(i hope this helps|let me know if|feel free to|happy to help|great question|certainly!|absolutely!|i'?d be glad to)"
        ),
    ),
    Rule(
        "U06",
        "warn",
        "filler; cut it or use the short form",
        r(
            r"\b(in order to|it is important to (note|remember) that|it'?s worth noting( that)?|due to the fact that|"
            r"at the end of the day|needless to say|for all intents and purposes|in today'?s (fast-paced|digital) world|"
            r"when it comes to|the fact that)\b"
        ),
    ),
    Rule(
        "U07",
        "info",
        "vague attribution; name the source or cut it",
        r(
            r"\b(experts (say|believe|agree)|studies (show|suggest)|research shows|many (people )?believe|it is widely (known|believed))\b"
        ),
    ),
    Rule(
        "U08",
        "info",
        "trailing -ing phrase that adds no fact",
        r(
            r", (highlighting|ensuring|showcasing|underscoring|emphasizing|emphasising|reflecting|fostering|cementing|solidifying) "
        ),
    ),
    Rule(
        "U09",
        "info",
        "abstract metaphor noun; use the concrete word",
        r(r"\b(landscape|journey|paradigm|north star|flywheel|ecosystem|beacon|cornerstone|linchpin|treasure trove)\b"),
    ),
    Rule(
        "U10",
        "warn",
        "fancy word; use 'use', 'help' or 'start'",
        r(r"\b(utili[sz](e|es|ed|ing|ation)|leverag(e|es|ed|ing)|facilitat(e|es|ed|ing)|commenc(e|es|ed|ing))\b"),
    ),
    Rule("U11", "info", "curly quote; use straight quotes", re.compile("[\u2018\u2019\u201c\u201d]")),
    Rule(
        "U12",
        "warn",
        "generic closer; end on a specific fact or plan",
        r(
            r"^\s*(in conclusion|in summary|to sum up|overall,|ultimately,)|the future (looks|is) bright|only time will tell|the possibilities are endless"
        ),
    ),
    Rule(
        "U13",
        "info",
        "praise or agreement opener; answer directly",
        r(r"^\s*(great|excellent|good|fantastic) (question|point|idea)\b|^\s*you'?re (absolutely )?right\b"),
    ),
    Rule(
        "U14",
        "info",
        "hedge stack; keep one hedge at most",
        r(r"\b(may|might|could|can)\b[^.?!]{0,30}\b(potentially|possibly|perhaps|arguably)\b"),
    ),
)

HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")
EMOJI = re.compile("[\U0001f300-\U0001faff\u2600-\u27bf\u2b50\u2705\u274c]")
BOLD_LABEL = re.compile(r"^\s*(?:[-*+]|\d+\.)?\s*\*\*(?P<label>[^*:]+):?\*\*:?\s+(?P<rest>.*)$")
SMALL_WORDS = {
    "a",
    "an",
    "and",
    "as",
    "at",
    "but",
    "by",
    "for",
    "in",
    "of",
    "on",
    "or",
    "the",
    "to",
    "vs",
    "via",
    "with",
}
FENCE = re.compile(r"^\s*(```|~~~)")
INLINE_CODE = re.compile(r"`[^`]*`")
LINK_TARGET = re.compile(r"\]\([^)]*\)|<https?://[^>]*>|https?://\S+")
HTML_COMMENT = re.compile(r"<!--.*?-->")


def visible(line: str) -> str:
    """The part of a line a reader sees as prose: no inline code, link targets or comments."""
    return HTML_COMMENT.sub("", LINK_TARGET.sub("]", INLINE_CODE.sub("`code`", line)))


def title_case(text: str) -> bool:
    words = [w for w in re.findall(r"[A-Za-z][\w'-]*", text) if w.lower() not in SMALL_WORDS]
    if len(words) < 3:
        return False
    capitalized = [w for w in words[1:] if w[0].isupper() and not w.isupper()]
    return len(capitalized) == len(words) - 1


def sentences_over(text: str, limit: int) -> bool:
    return any(len(s.split()) > limit for s in re.split(r"(?<=[.?!])\s+", text))


def scan_text(text: str, path: str = "<stdin>") -> list[Finding]:
    findings: list[Finding] = []
    in_fence = False
    silenced = False
    for number, raw in enumerate(text.splitlines(), 1):
        if FENCE.match(raw):
            in_fence = not in_fence
            continue
        lowered = raw.lower()
        if "unslop: off" in lowered:
            silenced = True
        if "unslop: on" in lowered:
            silenced = False
            continue
        if in_fence or silenced or "unslop: ignore" in lowered or "slop: ignore" in lowered:
            continue
        line = visible(raw)
        if not line.strip() or line.lstrip().startswith(("|---", "| ---", "<")):
            continue

        hits = [(rule.id, rule.level, rule.message) for rule in RULES if rule.pattern.search(line)]
        heading = HEADING.match(line)
        if heading:
            if EMOJI.search(heading.group(2)):
                hits.append(("U15", "warn", "decorative emoji in a heading"))
            if title_case(heading.group(2)):
                hits.append(("U16", "info", "title case heading; use sentence case"))
        bold = BOLD_LABEL.match(line)
        if bold and bold["rest"].lower().startswith(bold["label"].strip().lower()):
            hits.append(("U17", "warn", "bold label that the line repeats; drop the label"))
        if not heading and not line.lstrip().startswith("|") and sentences_over(line, LONG_SENTENCE):
            hits.append(("U18", "info", f"sentence over {LONG_SENTENCE} words; split it"))
        findings.extend(Finding(path, number, *hit, raw.strip()[:160]) for hit in hits)
    return findings


SAFE_FIXES = (
    (re.compile("[\u2018\u2019]"), "'"),
    (re.compile("[\u201c\u201d]"), '"'),
    (re.compile(r"\bin order to\b"), "to"),
    (re.compile(r"\bIn order to\b"), "To"),
    (re.compile(r"\butiliz(e|es|ed|ing)\b"), lambda m: "us" + m.group(1)),
)


def fix_text(text: str) -> str:
    out = []
    in_fence = False
    for line in text.splitlines(keepends=True):
        if FENCE.match(line):
            in_fence = not in_fence
        elif not in_fence and "unslop: ignore" not in line:
            for pattern, replacement in SAFE_FIXES:
                line = pattern.sub(replacement, line)
        out.append(line)
    return "".join(out)


def collect(paths: list[str]) -> list[Path]:
    files: list[Path] = []
    for name in paths:
        path = Path(name)
        if path.is_dir():
            for child in sorted(path.rglob("*")):
                if child.suffix in PROSE_EXTS and child.is_file() and not SKIP_DIRS & set(child.parts):
                    files.append(child)
        elif path.is_file():
            files.append(path)
        else:
            raise SystemExit(f"No such file or folder: {name}")
    return files


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("paths", nargs="*")
    parser.add_argument("--stdin", action="store_true", help="read the text from stdin")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--fix", action="store_true", help="apply safe fixes (quotes, 'in order to', 'utilize')")
    parser.add_argument("--min-level", choices=sorted(LEVELS), default="info")
    args = parser.parse_args(argv)
    if not args.paths and not args.stdin:
        parser.error("give files or folders, or --stdin")

    findings: list[Finding] = []
    if args.stdin:
        text = sys.stdin.read()
        if args.fix:
            text = fix_text(text)
            sys.stdout.write(text)
        findings += scan_text(text)
    for path in collect(args.paths):
        text = path.read_text(encoding="utf-8", errors="replace")
        if args.fix:
            fixed = fix_text(text)
            if fixed != text:
                path.write_text(fixed, encoding="utf-8")
                text = fixed
        findings += scan_text(text, str(path))

    floor = LEVELS[args.min_level]
    findings = [f for f in findings if LEVELS[f.level] >= floor]
    if args.json:
        json.dump([asdict(f) for f in findings], sys.stdout, indent=2)
        print()
    elif not (args.stdin and args.fix):
        for f in findings:
            print(f"{f.path}:{f.line}: {f.rule} [{f.level}] {f.message}\n    {f.text}")
        if not findings:
            print("No slop found.")
    return 1 if any(f.level == "warn" for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
