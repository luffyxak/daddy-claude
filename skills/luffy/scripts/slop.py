#!/usr/bin/env python3
"""Find the marks that lazy or machine-written changes leave behind.

Checks only what a change adds, so old code does not drown the signal:

    slop.py                     scan lines added since HEAD (plus untracked files)
    slop.py --base main         scan lines added since the merge base with main
    slop.py --staged            scan staged lines only
    slop.py FILE [FILE ...]     scan whole files
    slop.py --hook              read a Claude Code PostToolUse event on stdin and scan
                                the text that Write/Edit/MultiEdit just put in place

Exit codes: 0 clean, 1 findings (2 in --hook mode, which shows them to the agent).
Silence one line with a trailing `slop: ignore` comment. Set DADDY_SLOP=off to
disable the hook, or DADDY_SLOP=strict to report info-level findings too.

Standard library only.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

HASH_COMMENT = {
    ".py",
    ".rb",
    ".sh",
    ".bash",
    ".zsh",
    ".yaml",
    ".yml",
    ".toml",
    ".r",
    ".pl",
    ".ex",
    ".exs",
    ".tf",
    ".ps1",
    ".nim",
    ".jl",
}
SLASH_COMMENT = {
    ".js",
    ".mjs",
    ".cjs",
    ".jsx",
    ".ts",
    ".tsx",
    ".mts",
    ".cts",
    ".go",
    ".rs",
    ".java",
    ".kt",
    ".kts",
    ".scala",
    ".c",
    ".h",
    ".cc",
    ".cpp",
    ".cxx",
    ".hpp",
    ".cs",
    ".swift",
    ".dart",
    ".php",
    ".m",
    ".mm",
    ".vue",
    ".svelte",
    ".astro",
    ".sol",
    ".zig",
    ".fs",
    ".groovy",
    ".css",
    ".scss",
    ".less",
}
DASH_COMMENT = {".sql", ".lua", ".hs"}
CODE_EXTS = HASH_COMMENT | SLASH_COMMENT | DASH_COMMENT
JS_LIKE = {".js", ".mjs", ".cjs", ".jsx", ".ts", ".tsx", ".mts", ".cts", ".vue", ".svelte", ".astro"}
TS_LIKE = {".ts", ".tsx", ".mts", ".cts"}
PROSE_EXTS = {".md", ".mdx", ".rst", ".txt"}
LEVELS = {"error": 3, "warn": 2, "info": 1}


@dataclass
class Finding:
    path: str
    line: int
    rule: str
    level: str
    message: str
    text: str


@dataclass
class Rule:
    rule: str
    level: str
    message: str
    pattern: re.Pattern
    exts: set | None = None  # None: every code file
    where: str = "code"  # code, comment, any


def r(pattern: str, flags: int = 0) -> re.Pattern:
    return re.compile(pattern, flags)


PLACEHOLDER_NAMES = r"(foo|bar|baz|qux|temp\d*|tmp\d*|data\d+|result\d+|thing\d*|stuff|my_?[Ff]unction|my_?[Vv]ar\w*|do_?[Ss]tuff|handle_?[Ss]tuff|test123)"
VERSIONED_NAMES = r"\w+(_v\d+|_new|_old|_copy|_backup|_final|_fixed|_updated|_improved|_enhanced|V\d+|Fixed|Final|Improved|Enhanced|Updated)"
DEFINITION = r"^\s*(export\s+)?(async\s+)?(def|function|func|fn|class|const|let|var|type|interface|struct|enum|pub fn|pub struct)\s+"

RULES = [
    # Left-behind debugging
    Rule("S001", "error", "debugger statement left in", r(r"^\s*debugger;?\s*$"), JS_LIKE),
    Rule(
        "S002", "error", "breakpoint left in", r(r"\b(breakpoint\(\)|pdb\.set_trace\(\)|ipdb\.set_trace\(\))"), {".py"}
    ),
    Rule("S003", "error", "debugger left in", r(r"\b(binding\.pry|byebug)\b"), {".rb"}),
    Rule(
        "S004",
        "warn",
        "console.log left in; use the project's logger or remove it",
        r(r"\bconsole\.(log|debug)\("),
        JS_LIKE,
    ),
    Rule("S005", "warn", "dbg! left in", r(r"\bdbg!\("), {".rs"}),
    Rule("S006", "warn", "var_dump/dd left in", r(r"\b(var_dump|dd|dump)\("), {".php"}),
    # Elided or fake work
    Rule(
        "S010",
        "error",
        "elided code: the change says 'existing code' instead of containing it",
        r(
            r"(\.\.\.|…)\s*(rest of|existing|remaining|previous|other|same as)\b.*(code|logic|implementation|methods|functions|unchanged)",
            re.I,
        ),
        None,
        "any",
    ),
    Rule(
        "S011",
        "error",
        "stub left where an implementation should be",
        r(
            r"(raise NotImplementedError|throw new Error\(\s*['\"`]not implemented|unimplemented!\(|todo!\(|panic\(\s*\"not implemented)",
            re.I,
        ),
    ),  # slop: ignore
    Rule(
        "S012",
        "error",
        "placeholder body",
        r(r"(//|#)\s*(implement(ation)? (here|this|goes here)|your code here|add (your )?logic here)", re.I),
        None,
        "any",
    ),
    # Narration and filler in comments
    Rule(
        "S020",
        "warn",
        "comment narrates the edit instead of explaining the code; history belongs in the commit message",
        r(
            r"^(added|adding|updated|changed|modified|fixed|removed|refactored|new:|now (we|it|this)|here we|we (now|need to|will|then)|step \d+[:.]|let's|as requested|per (your|the user's) request|the following (code|function))\b",
            re.I,
        ),
        None,
        "comment",
    ),
    Rule(
        "S021",
        "warn",
        "comment restates the code",
        r(
            r"^(this|the) (function|method|class|variable|constant|line|code|loop) (is used to |will |is responsible for )?(returns?|creates?|handles?|defines?|initiali[sz]es?|sets?|gets?|checks?|loops?|stores?)\b",
            re.I,
        ),
        None,
        "comment",
    ),
    Rule(
        "S022",
        "warn",
        "marketing words in a comment",
        r(
            r"\b(seamless(ly)?|robust|comprehensive|cutting[- ]edge|state[- ]of[- ]the[- ]art|delve|leverag(e|es|ing)|supercharg\w*|blazing(ly)? fast|world[- ]class|game[- ]chang\w*|elegant(ly)? handles?|powerful)\b",
            re.I,
        ),
        None,
        "comment",
    ),
    Rule(
        "S023",
        "warn",
        "emoji in code; keep them out of comments, logs and identifiers",
        r(r"[\U0001F300-\U0001FAFF\u2705\u274C\u2728\u26A0]"),
        None,
        "any",
    ),
    Rule(
        "S024",
        "warn",
        "TODO without an owner or ticket; finish it or link the issue",
        r(r"\b(TODO|FIXME|XXX|HACK)\b(?!\s*\(\w+\)|:?\s*(#\d+|https?://|[A-Z][A-Z0-9]+-\d+))"),
        None,
        "comment",
    ),
    # Names
    Rule(
        "S030", "warn", "placeholder name; name it for what it holds or does", r(DEFINITION + PLACEHOLDER_NAMES + r"\b")
    ),
    Rule(
        "S031",
        "warn",
        "versioned name; change the original instead of adding a copy",
        r(DEFINITION + VERSIONED_NAMES + r"\b"),
    ),
    # Error handling and types
    Rule(
        "S040",
        "error",
        "exception swallowed silently",
        r(r"^\s*except(\s+[\w.]+(\s+as\s+\w+)?|\s*\([^)]*\))?\s*:\s*(pass|\.\.\.)\s*$"),
        {".py"},
    ),
    Rule(
        "S041",
        "error",
        "error swallowed by an empty catch",
        r(r"catch\s*(\([^)]*\))?\s*\{\s*\}"),
        JS_LIKE | {".java", ".kt", ".cs", ".php", ".swift", ".dart", ".scala"},
    ),
    Rule("S042", "warn", "bare except catches KeyboardInterrupt and SystemExit too", r(r"^\s*except\s*:"), {".py"}),
    Rule("S043", "warn", "`any` turns off the type checker here", r(r"(:\s*any\b|\bas any\b|<any>)"), TS_LIKE),
    Rule(
        "S044",
        "warn",
        "suppression without a reason",
        r(
            r"(@ts-ignore|@ts-nocheck|eslint-disable(-next-line)?\s*$|#\s*type:\s*ignore\s*$|#\s*noqa\s*$|//\s*nolint\s*$)"
        ),
        None,
        "any",
    ),  # slop: ignore
    Rule("S045", "info", "error discarded", r(r"^\s*_\s*=\s*err\b"), {".go"}),
    # Secrets
    Rule(
        "S050",
        "error",
        "looks like a private key",
        r(r"-----BEGIN (RSA |EC |DSA |OPENSSH |PGP )?PRIVATE KEY-----"),
        None,
        "any",
    ),
    Rule(
        "S051",
        "error",
        "looks like a live credential",
        r(
            r"\b(AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{40,}|gh[ousr]_[A-Za-z0-9]{36}|xox[abprs]-[A-Za-z0-9-]{10,}|sk-(proj-|ant-)?[A-Za-z0-9_\-]{24,}|AIza[0-9A-Za-z_\-]{35}|sk_live_[0-9a-zA-Z]{24,})"
        ),
        None,
        "any",
    ),
]

PROSE_RULES = [
    Rule(
        "P001",
        "warn",
        "marketing words; say what it does",
        r(
            r"\b(seamless(ly)?|cutting[- ]edge|state[- ]of[- ]the[- ]art|delve|supercharg\w*|blazing(ly)? fast|world[- ]class|game[- ]chang\w*|unleash|revolutioni[sz]\w*|next[- ]level|best[- ]in[- ]class)\b",
            re.I,
        ),
        PROSE_EXTS,
        "any",
    ),
    Rule(
        "P002",
        "info",
        "stock AI phrasing",
        r(
            r"\b(it'?s worth noting|in today'?s (fast-paced|digital)|in conclusion|whether you'?re a|look no further|dive (deep|into)|empower(s|ing)? you)\b",
            re.I,
        ),
        PROSE_EXTS,
        "any",
    ),
    Rule(
        "P003",
        "info",
        "multiplier claim with no measurement behind it",
        r(r"\b\d{2,}x (faster|better|more powerful|more productive)\b", re.I),
        PROSE_EXTS,
        "any",
    ),
]

REPORT_FILE = re.compile(
    r"^(IMPLEMENTATION|SUMMARY|CHANGES?(_MADE)?|NOTES|PLAN|TODO|FIXES|PROGRESS|REPORT|ANALYSIS)[\w-]*\.md$", re.I
)
COPY_FILE = re.compile(r"(_backup|_old|_copy|_new|_v\d+|_final|\.bak|\.orig|~)(\.\w+)?$|^copy of ", re.I)
EXCEPT_OPEN = re.compile(r"^\s*except\b[^#]*:\s*(#.*)?$")
CATCH_OPEN = re.compile(r"\bcatch\s*(\([^)]*\))?\s*\{\s*$")
CATCH_LANGS = JS_LIKE | {".java", ".kt", ".cs", ".php", ".swift", ".dart", ".scala"}
CODE_LIKE_COMMENT = re.compile(
    r"(;\s*$|\{\s*$|^\s*\}|^[\w.]+\(.*\)\s*$|^return\s+[\w.\[\]()]+\s*$|^\s*(if|for|while|return|const|let|var|def|import|from|print|console\.)\b.*[(=:])"
)


# --------------------------------------------------------------------------- scanning


def comment_text(line: str, ext: str) -> str | None:
    stripped = line.strip()
    if ext in HASH_COMMENT:
        if stripped.startswith("#!") or stripped.startswith("#include"):
            return None
        match = re.search(r"(?:^|\s)#\s?(.*)$", line)
        return match.group(1).strip() if match else None
    if ext in SLASH_COMMENT:
        if stripped.startswith(("*", "/*")):
            return stripped.lstrip("/*").rstrip("*/").strip()
        match = re.search(r"(?:^|[\s;{}),])//+\s?(.*)$", line)
        return match.group(1).strip() if match else None
    if ext in DASH_COMMENT:
        match = re.search(r"(?:^|\s)--\s?(.*)$", line)
        return match.group(1).strip() if match else None
    return None


def code_portion(line: str, comment: str | None) -> str:
    """The part of a line before its trailing comment."""
    if not comment:
        return line
    start = line.rfind(comment)
    return line[:start] if start > 0 else line


def scan_lines(path: str, numbered_lines: list[tuple[int, str]], min_level: str = "info") -> list[Finding]:
    ext = Path(path).suffix.lower()
    findings: list[Finding] = []
    is_prose = ext in PROSE_EXTS
    if not is_prose and ext not in CODE_EXTS:
        return findings
    rules = PROSE_RULES if is_prose else RULES
    floor = LEVELS[min_level]
    commented_code_run: list[int] = []
    in_fence = False
    previous: tuple[int, str] | None = None

    def flush_run() -> None:
        if len(commented_code_run) >= 3:
            start = commented_code_run[0]
            findings.append(
                Finding(
                    path,
                    start,
                    "S060",
                    "warn",
                    f"{len(commented_code_run)} lines of commented-out code; delete it, git keeps history",
                    "",
                )
            )
        commented_code_run.clear()

    for number, line in numbered_lines:
        if "slop: ignore" in line:
            continue
        if is_prose and line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        comment = None if is_prose else comment_text(line, ext)
        for rule in rules:
            if LEVELS[rule.level] < floor:
                continue
            if rule.exts is not None and ext not in rule.exts:
                continue
            if rule.where == "comment":
                if comment is None or not rule.pattern.search(comment):
                    continue
            elif rule.where == "code":
                if not rule.pattern.search(code_portion(line, comment)):
                    continue
            elif not rule.pattern.search(line):
                continue
            findings.append(Finding(path, number, rule.rule, rule.level, rule.message, line.strip()[:160]))
        swallowed = swallowed_error(ext, previous, number, line)
        if swallowed and LEVELS["error"] >= floor:
            findings.append(
                Finding(
                    path,
                    previous[0],
                    swallowed,
                    "error",
                    "error swallowed: the handler does nothing",
                    previous[1].strip()[:160],
                )
            )
        if line.strip():
            previous = (number, line)
        if comment is not None and line.strip().startswith(("#", "//", "--")) and CODE_LIKE_COMMENT.search(comment):
            if commented_code_run and number != commented_code_run[-1] + 1:
                flush_run()
            commented_code_run.append(number)
        else:
            flush_run()
    flush_run()
    return findings


def swallowed_error(ext: str, previous: tuple[int, str] | None, number: int, line: str) -> str | None:
    """Catch the two-line forms of an empty handler: `except X:` then `pass`, `catch (e) {` then `}`."""
    if previous is None or previous[0] != number - 1:
        return None
    if ext == ".py" and re.match(r"^\s*(pass|\.\.\.)\s*$", line) and EXCEPT_OPEN.match(previous[1]):
        return "S040"
    if ext in CATCH_LANGS and re.match(r"^\s*\}", line) and CATCH_OPEN.search(previous[1]):
        return "S041"
    return None


def scan_new_file_name(path: str) -> list[Finding]:
    name = Path(path).name
    findings = []
    if "/" not in path and REPORT_FILE.match(name):
        findings.append(
            Finding(path, 0, "F001", "warn", "report file nobody asked for; put the summary in the PR or the reply", "")
        )
    if COPY_FILE.search(Path(path).stem + Path(path).suffix if Path(path).suffix else name):
        findings.append(Finding(path, 0, "F002", "warn", "copy of a file; edit the original instead", ""))
    return findings


# --------------------------------------------------------------------------- inputs


def git(*args: str) -> str:
    result = subprocess.run(["git", *args], capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise SystemExit(f"slop.py: git {' '.join(args)} failed: {result.stderr.strip()}")
    return result.stdout


def added_lines_from_diff(diff: str) -> dict[str, list[tuple[int, str]]]:
    files: dict[str, list[tuple[int, str]]] = {}
    current = None
    line_no = 0
    for raw in diff.splitlines():
        if raw.startswith("+++ "):
            target = raw[4:].strip()
            current = None if target == "/dev/null" else target[2:] if target.startswith("b/") else target
            if current is not None:
                files.setdefault(current, [])
        elif raw.startswith("@@"):
            match = re.search(r"\+(\d+)", raw)
            line_no = int(match.group(1)) if match else 0
        elif current is not None and raw.startswith("+") and not raw.startswith("+++"):
            files[current].append((line_no, raw[1:]))
            line_no += 1
        elif current is not None and not raw.startswith("-"):
            line_no += 1
    return files


def read_numbered(path: Path) -> list[tuple[int, str]]:
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []
    return list(enumerate(text.splitlines(), start=1))


def hook_payload(stdin_text: str) -> tuple[str, list[tuple[int, str]]] | None:
    try:
        event = json.loads(stdin_text or "{}")
    except ValueError:
        return None
    tool_input = event.get("tool_input") or {}
    path = tool_input.get("file_path") or tool_input.get("path") or ""
    if not path:
        return None
    pieces: list[str] = []
    if isinstance(tool_input.get("content"), str):
        pieces.append(tool_input["content"])
    if isinstance(tool_input.get("new_string"), str):
        pieces.append(tool_input["new_string"])
    for edit in tool_input.get("edits") or []:
        if isinstance(edit, dict) and isinstance(edit.get("new_string"), str):
            pieces.append(edit["new_string"])
    text = "\n".join(pieces)
    file_lines = read_numbered(Path(path))
    numbered: list[tuple[int, str]] = []
    wanted = set(text.splitlines())
    for number, line in file_lines:  # report real line numbers when the file is on disk
        if line in wanted and line.strip():
            numbered.append((number, line))
    if not numbered:
        numbered = list(enumerate(text.splitlines(), start=1))
    return path, numbered


# --------------------------------------------------------------------------- output


def format_findings(findings: list[Finding]) -> str:
    order = sorted(findings, key=lambda f: (-LEVELS[f.level], f.path, f.line))
    lines = []
    for f in order:
        where = f"{f.path}:{f.line}" if f.line else f.path
        lines.append(f"{where}  {f.level.upper():5}  {f.rule}  {f.message}")
        if f.text:
            lines.append(f"    {f.text}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Find slop in what a change adds.")
    parser.add_argument("files", nargs="*", help="scan these whole files instead of a diff")
    parser.add_argument("--base", help="diff against the merge base with this ref")
    parser.add_argument("--staged", action="store_true", help="scan staged changes")
    parser.add_argument("--hook", action="store_true", help="read a Claude Code hook event on stdin")
    parser.add_argument("--json", action="store_true", help="print findings as JSON")
    parser.add_argument("--min-level", choices=list(LEVELS), default="warn")
    parser.add_argument("--exclude", action="append", default=[], help="glob of paths to skip (repeatable)")
    args = parser.parse_args(argv)

    mode = os.environ.get("DADDY_SLOP", "warn").lower()
    min_level = "info" if mode == "strict" else args.min_level

    findings: list[Finding] = []
    if args.hook:
        if mode == "off":
            return 0
        payload = hook_payload(sys.stdin.read())
        if payload is None:
            return 0
        path, numbered = payload
        findings = scan_lines(path, numbered, min_level)
        if findings:
            print(
                "Slop check on the edit you just made (fix these, or add `slop: ignore` on a line that is intended):",
                file=sys.stderr,
            )
            print(format_findings(findings), file=sys.stderr)
            return 2
        return 0

    if args.files:
        for name in args.files:
            findings += scan_lines(name, read_numbered(Path(name)), min_level)
    else:
        ref = git("merge-base", args.base, "HEAD").strip() if args.base else "HEAD"
        target = ["--cached"] if args.staged else [ref]
        added = added_lines_from_diff(git("diff", *target, "--unified=0", "--no-color"))
        new_files: set[str] = set()
        for line in git("diff", *target, "--name-status", "--no-color").splitlines():
            parts = line.split("\t")
            if parts[0] == "A":
                new_files.add(parts[-1])
        if not args.staged:
            for untracked in git("ls-files", "--others", "--exclude-standard").splitlines():
                added[untracked] = read_numbered(Path(untracked))
                new_files.add(untracked)
        for path, numbered in added.items():
            if any(Path(path).match(glob) for glob in args.exclude):
                continue
            findings += scan_lines(path, numbered, min_level)
        for path in sorted(new_files):
            if not any(Path(path).match(glob) for glob in args.exclude):
                findings += scan_new_file_name(path)

    if args.json:
        print(json.dumps([asdict(f) for f in findings], indent=2))
    elif findings:
        print(format_findings(findings))
        errors = sum(f.level == "error" for f in findings)
        print(f"\n{len(findings)} finding(s), {errors} error(s).")
    else:
        print("No slop found in the scanned lines.")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
