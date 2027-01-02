#!/usr/bin/env python3
"""Check scripts and repository files before they are merged.

Run it from the repository root:

    python tools/check_scripts.py                  check every file
    python tools/check_scripts.py path/to/file.sql check the files you name
    python tools/check_scripts.py --changed-since origin/main

The check only reads files. It never connects to a database and never runs a
script. Python 3.9 or newer is enough, with no extra packages.
See docs/automated-checks.md for what it checks and what it cannot see.
"""

from __future__ import annotations

import argparse
import json
import os
import posixpath
import re
import subprocess
import sys
from dataclasses import dataclass, field

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import layout  # noqa: E402
import risk_scan  # noqa: E402
import script_header  # noqa: E402
import secret_scan  # noqa: E402

PLATFORMS = tuple(layout.PLATFORMS)
NAME_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
MAX_NAME_LENGTH = 60
MAX_FILE_BYTES = 2 * 1024 * 1024
BINARY_OK = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico"}
FIXTURE_PREFIX = "tests/fixtures/"
TOOLING_PREFIXES = ("tools/", "tests/", ".github/")
MAX_REPEATS = 20


@dataclass(frozen=True)
class Issue:
    severity: str  # error, warning or flag
    path: str
    line: int
    column: int
    code: str
    message: str


@dataclass
class FileResult:
    path: str
    kind: str
    is_script: bool = False
    language: str = ""
    label: str = ""
    findings: list = field(default_factory=list)
    flagged: bool = False
    flag_reasons: list = field(default_factory=list)
    issues: list = field(default_factory=list)
    header: object = None


@dataclass
class PathInfo:
    kind: str  # catalog, template, fixture, tooling or other
    platform: str = ""
    parts: tuple = ()


def classify(rel: str) -> PathInfo:
    parts = tuple(rel.split("/"))
    if parts[0] in PLATFORMS:
        return PathInfo("catalog", parts[0], parts)
    if rel.startswith("templates/"):
        name = parts[-1].lower()
        platform = "sql-server" if "tsql" in name else "postgres" if "postgres" in name else ""
        return PathInfo("template", platform, parts)
    if rel.startswith(FIXTURE_PREFIX):
        return PathInfo("fixture", "", parts)
    if rel.startswith(TOOLING_PREFIXES):
        return PathInfo("tooling", "", parts)
    return PathInfo("other", "", parts)


def folder_hint(parts: tuple) -> str:
    """Explain a folder name that is a near miss, such as sqlserver, SQLServer or Health-Checks."""
    platform = layout.suggest_platform(parts[0])
    if platform and parts[0] != platform:
        return (
            f" The folder '{parts[0]}' should be named {platform}. Platform folders are lowercase with a hyphen between "
            "words, so that the same path works on Windows, macOS and Linux and matches the website."
        )
    if parts[0] in PLATFORMS and len(parts) > 1:
        topic = layout.suggest_topic(parts[0], parts[1])
        if topic and parts[1] != topic:
            return f" The folder '{parts[1]}' should be named {topic}. Folder names are lowercase with a hyphen between words."
        replacement = layout.RETIRED_TOPICS.get(parts[1])
        if replacement:
            return f" The {parts[1]} folder was merged into {replacement}."
    return ""


def no_folder_for(platform: str, ext: str) -> str:
    languages = ", ".join(f"{lang} ({layout.LANGUAGES[lang][1]})" for lang in layout.PLATFORMS[platform]["languages"])
    return (
        f"{platform} has no language folder for {ext} files. Its language folders are {languages}. "
        "Open an issue if a script needs another language."
    )


def location_problem(parts: tuple, ext: str) -> str:
    """Why a script in a platform folder is in the wrong place, or an empty string when it is fine."""
    platform = parts[0]
    topics = layout.PLATFORMS[platform]["topics"]
    languages = layout.PLATFORMS[platform]["languages"]
    expected = layout.language_for_extension(platform, ext)
    where = (
        f"Scripts go in {platform}/<topic>/<language>/, where the topic is one of {', '.join(topics)} "
        f"and the language is one of {', '.join(languages)}."
    )
    if len(parts) < 3 or parts[1] not in topics:
        return "is in the wrong place. " + where + folder_hint(parts)
    if len(parts) == 3:
        if expected:
            return f"is directly in the topic folder. Put it in {platform}/{parts[1]}/{expected}/, the folder for its language."
        return "is directly in the topic folder. " + no_folder_for(platform, ext)
    if parts[2] not in languages:
        suggestion = layout.suggest_language(platform, parts[2])
        if suggestion:
            return f"is in a folder named '{parts[2]}', which should be named {suggestion}. The language folders for {platform} are {', '.join(languages)}."
        if expected:
            return f"is in '{parts[2]}', which isn't a language folder. Put it in {platform}/{parts[1]}/{expected}/, the folder for its language."
        return f"is in '{parts[2]}', which isn't a language folder. " + no_folder_for(platform, ext)
    if len(parts) > 4:
        return f"is in a folder below {platform}/{parts[1]}/{parts[2]}/. Put it directly in the language folder, with no deeper folders."
    if layout.LANGUAGES[parts[2]][1] != ext:
        if expected:
            return f"is a {ext} file in the {parts[2]} folder. Move it to {platform}/{parts[1]}/{expected}/."
        return f"is a {ext} file in the {parts[2]} folder. " + no_folder_for(platform, ext)
    return ""


def scanner_language(ext: str, platform: str, template_name: str = "") -> str:
    if ext == ".sql":
        if platform == "sql-server":
            return "tsql"
        if platform == "postgres":
            return "pgsql"
        return ""
    return {".ps1": "powershell", ".sh": "bash", ".py": "python"}.get(ext, "")


def read_text(full_path: str):
    """Return (text, problem, line). text is None when the file cannot be read as text."""
    try:
        with open(full_path, "rb") as handle:
            data = handle.read(MAX_FILE_BYTES + 1)
    except OSError as error:
        return None, f"could not be read ({error.strerror or error})", 1
    if len(data) > MAX_FILE_BYTES:
        return None, "is larger than 2 MB. This repository is for scripts, not data or archives", 1
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return (
            None,
            "is saved as UTF-16 (for example the SSMS 'Unicode' option). Save it again as UTF-8 so it can be checked",
            1,
        )
    if b"\x00" in data:
        return None, "looks like a binary file, so it cannot be checked", 1
    try:
        return data.decode("utf-8-sig"), None, 1
    except UnicodeDecodeError as error:
        line = data.count(b"\n", 0, error.start) + 1
        return None, f"is not valid UTF-8 (first problem near line {line}). Save it again as UTF-8", line


def check_file(root: str, rel: str) -> FileResult:
    info = classify(rel)
    ext = posixpath.splitext(rel)[1].lower()
    result = FileResult(rel, info.kind, is_script=ext in script_header.EXTENSIONS)

    def add(severity, line, column, code, message):
        result.issues.append(Issue(severity, rel, line, column, code, message))

    full = os.path.join(root, *rel.split("/"))

    reason = secret_scan.forbidden_path(rel)
    if reason:
        add("error", 1, 1, "forbidden-file", f"is {reason}, so it cannot be committed here. {secret_scan.FORBIDDEN_HELP}")
        return result
    if os.path.islink(full):
        add("error", 1, 1, "symlink", "is a symbolic link. Symbolic links are not accepted because they can point outside the repository.")
        return result
    if info.kind == "catalog" and not result.is_script and posixpath.basename(rel) != "README.md":
        add(
            "error",
            1,
            1,
            "unsupported-file",
            "isn't a script type this repository accepts. Platform folders hold .sql, .ps1 and .sh scripts and README.md files, "
            "and Windows batch files aren't accepted because PowerShell covers the same jobs and can be checked.",
        )
        return result
    if ext in BINARY_OK:
        return result

    text, problem, problem_line = read_text(full)
    if text is None:
        add("error", problem_line, 1, "unreadable-file", "file " + problem + ".")
        if result.is_script:
            result.flagged = True
            result.flag_reasons.append("the file could not be read, so it could not be checked")
        return result

    for secret in secret_scan.scan_secrets(text):
        if secret.severity == "warning":
            if info.kind in {"tooling", "fixture"}:
                continue  # test data and tooling often contain made-up host names and paths
            add("warning", secret.line, secret.column, secret.rule, secret.message)
            continue
        add(
            secret.severity,
            secret.line,
            secret.column,
            "secret-" + secret.rule,
            secret.message + " (the value is not shown). Use a placeholder, and rotate it if it was ever real.",
        )

    if not result.is_script:
        return result
    if info.kind == "fixture":
        return result
    if info.kind == "tooling":
        if ext in {".py", ".sh"}:
            return result
        add("error", 1, 1, "script-location", "is a script file in a folder for repository tooling. Scripts belong in sql-server/<topic>/<language>/ or postgres/<topic>/<language>/.")
        return result
    if info.kind == "other":
        add(
            "error",
            1,
            1,
            "script-location",
            "is a script file outside the catalog. Put it in sql-server/<topic>/<language>/ or postgres/<topic>/<language>/." + folder_hint(info.parts),
        )
        return result

    check_script(result, text, ext, info, add)
    return result


def check_script(result: FileResult, text: str, ext: str, info: PathInfo, add) -> None:
    rel = result.path
    is_template = info.kind == "template"
    platform = info.platform

    if info.kind == "catalog":
        problem = location_problem(info.parts, ext)
        if problem:
            add("error", 1, 1, "script-location", problem)
        stem = posixpath.splitext(info.parts[-1])[0]
        if ext != posixpath.splitext(info.parts[-1])[1] or not NAME_PATTERN.match(stem) or len(stem) > MAX_NAME_LENGTH:
            add(
                "error",
                1,
                1,
                "script-name",
                f"has a file name that breaks the naming convention. Use lowercase words joined with hyphens, at most {MAX_NAME_LENGTH} characters, for example blocking-sessions{ext}.",
            )

    extracted = script_header.extract_header(text, ext)
    header = None
    if extracted is None:
        opener = {".sql": "/* ... */", ".ps1": "<# ... #>"}.get(ext, "# comment lines")
        add(
            "error",
            1,
            1,
            "header-missing",
            f"has no header comment. Start the file with a {opener} block that lists the required fields. Copy one from the templates folder.",
        )
        result.flagged = True
        result.flag_reasons.append("the header is missing")
    else:
        body, first_line = extracted
        header, duplicate_problems = script_header.parse_fields(body, first_line)
        result.header = header
        problems = duplicate_problems + script_header.validate_header(
            header, platform or None, ext, allow_placeholders=is_template
        )
        for p in problems:
            add("error", p.line, 1, p.code, p.message)
        if problems and not is_template:
            result.flagged = True
            result.flag_reasons.append("the header is incomplete or invalid")

    language = scanner_language(ext, platform)
    if not language:
        return
    result.language = language
    try:
        findings = risk_scan.scan_text(text, language)
    except risk_scan.ScanError as error:
        add("error", error.line, 1, "scan-failed", f"could not be scanned for risky operations: {error}. Fix the syntax problem so it can be checked.")
        result.flagged = True
        result.flag_reasons.append("it could not be scanned")
        return
    result.findings = findings
    for f in findings:
        message = f"{f.operation} ({', '.join(f.categories)}). This needs a closer look from a reviewer."
        if f.note:
            message += " " + f.note + "."
        add("flag", f.line, f.column, "risky-operation", message)
    if findings:
        result.flagged = True
        ops = sorted({f.operation for f in findings})
        result.flag_reasons.append("risky operations found: " + ", ".join(ops[:8]) + ("..." if len(ops) > 8 else ""))

    if is_template or header is None:
        return
    label = script_header.SAFETY_LABELS.get(header.values.get("safety_label", "").strip().lower(), "")
    result.label = label
    if label == "Makes changes":
        result.flagged = True
        result.flag_reasons.append("the script says it makes changes")
    declared, unknown = script_header.parse_changes(header.values.get("changes_made", "")) if header.values.get("changes_made") else ([], [])
    if label == "Read-only":
        repeats = 0
        for f in findings:
            hard = [c for c in f.categories if c in risk_scan.HARD_CATEGORIES]
            if hard:
                repeats += 1
                if repeats <= MAX_REPEATS:
                    add(
                        "error",
                        f.line,
                        f.column,
                        "label-mismatch",
                        f"is labeled Read-only but contains {f.operation}. Change the label to 'Makes changes' and list it under 'Changes made', or remove it.",
                    )
        if repeats > MAX_REPEATS:
            add("error", 1, 1, "label-mismatch", f"has {repeats - MAX_REPEATS} more operations that a Read-only script should not contain.")
    elif label == "Makes changes" and not unknown and declared:
        seen = {}
        for f in findings:
            for c in f.categories:
                seen.setdefault(c, f)
        for category, f in seen.items():
            if category not in declared:
                add(
                    "error",
                    f.line,
                    f.column,
                    "changes-not-declared",
                    f"contains {f.operation}, but 'Changes made' does not list '{category}'. Add it so reviewers know what to expect.",
                )


def git(root, *args):
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, check=False)


def discover(root: str, paths, changed_since):
    """Return repository-relative file paths to check."""
    if changed_since:
        base = git(root, "merge-base", changed_since, "HEAD")
        if base.returncode != 0:
            raise SystemExit(f"Could not find a common commit with '{changed_since}'. Fetch it first, for example 'git fetch origin main'.")
        diff = git(root, "diff", "--name-only", "--diff-filter=ACMR", base.stdout.strip())
        other = git(root, "ls-files", "--others", "--exclude-standard")
        if diff.returncode != 0 or other.returncode != 0:
            raise SystemExit("Could not list the changed files with git.")
        names = [n for n in (diff.stdout + other.stdout).splitlines() if n]
    elif paths:
        names = []
        for p in paths:
            full = os.path.abspath(p)
            rel = os.path.relpath(full, root).replace(os.sep, "/")
            if os.path.isdir(full):
                for folder, dirs, files in os.walk(full):
                    dirs[:] = [d for d in dirs if d != ".git"]
                    for name in files:
                        names.append(os.path.relpath(os.path.join(folder, name), root).replace(os.sep, "/"))
            elif os.path.lexists(full):
                names.append(rel)
            else:
                raise SystemExit(f"{p} does not exist.")
    else:
        listed = git(root, "ls-files", "--cached", "--others", "--exclude-standard")
        if listed.returncode == 0:
            names = [n for n in listed.stdout.splitlines() if n]
        else:
            names = []
            for folder, dirs, files in os.walk(root):
                dirs[:] = [d for d in dirs if d != ".git"]
                for name in files:
                    names.append(os.path.relpath(os.path.join(folder, name), root).replace(os.sep, "/"))
    return sorted({n for n in names if os.path.lexists(os.path.join(root, *n.split("/")))})


def check_files(root: str, rels):
    return [check_file(root, rel) for rel in rels]


def tracked_files(root: str):
    """Every file Git tracks, so that a changed file is also compared with the ones that weren't touched."""
    try:
        listed = git(root, "ls-files", "--cached")
    except OSError:
        return []
    return [n for n in listed.stdout.splitlines() if n] if listed.returncode == 0 else []


def case_conflict_groups(paths):
    """Find files and folders whose paths match apart from capital letters.

    Windows and macOS treat such paths as the same name, so a clone there would lose one of them.
    Only the shallowest conflict in a branch of folders is reported.
    """
    seen = {}
    for path in set(paths):
        parts = path.split("/")
        for depth in range(1, len(parts) + 1):
            prefix = "/".join(parts[:depth])
            seen.setdefault(prefix.lower(), set()).add(prefix)
    clashing = {key for key, names in seen.items() if len(names) > 1}
    return sorted(
        sorted(names)
        for key, names in seen.items()
        if key in clashing and posixpath.dirname(key) not in clashing
    )


def case_conflict_issues(rels, tracked):
    """Return {path: [Issue]} for the checked files that clash with each other or with tracked files."""
    everything = set(rels) | set(tracked)
    issues = {}
    for group in case_conflict_groups(everything):
        for name in group:
            others = ", ".join(f"'{other}'" for other in group if other != name)
            owner = next((r for r in sorted(rels) if r == name or r.startswith(name + "/")), None)
            if owner is None:
                continue
            message = (
                f"has a path that is the same as {others} apart from capital letters. Windows and macOS treat names that "
                "differ only by case as one name, so a clone there would lose one of them. Rename or remove one, and use lowercase."
            )
            issues.setdefault(owner, []).append(Issue("error", owner, 1, 1, "case-conflict", message))
    return issues


def _escape(value: str, prop: bool = False) -> str:
    value = value.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
    return value.replace(":", "%3A").replace(",", "%2C") if prop else value


def format_issue(issue: Issue, style: str) -> str:
    if style == "github":
        level = {"error": "error", "warning": "warning", "flag": "notice"}[issue.severity]
        title = "Needs extra review" if issue.severity == "flag" else issue.code
        return (
            f"::{level} file={_escape(issue.path, True)},line={issue.line},col={issue.column},"
            f"title={_escape(title, True)}::{_escape(issue.message)}"
        )
    label = {"flag": "review"}.get(issue.severity, issue.severity)
    return f"{issue.path}:{issue.line}:{issue.column}: {label} [{issue.code}] {issue.message}"


def summarize(results) -> str:
    issues = [i for r in results for i in r.issues]
    errors = sum(1 for i in issues if i.severity == "error")
    warnings = sum(1 for i in issues if i.severity == "warning")
    flagged = [r for r in results if r.flagged]
    lines = ["## Script checks", "", f"Checked {len(results)} files. {errors} errors, {warnings} warnings, {len(flagged)} files need a closer look from a reviewer.", ""]
    if flagged:
        lines += ["| File | Why it needs a closer look |", "|---|---|"]
        for r in flagged:
            lines.append(f"| {r.path} | {'; '.join(r.flag_reasons)} |")
        lines.append("")
    languages = sorted({r.language for r in results if r.language})
    if languages:
        lines.append("What this check cannot see")
        lines.append("")
        for language in languages:
            lines.append(f"- {risk_scan.SCAN_LIMITS[language]}")
        lines.append("- A clean result does not prove a script is safe. A person still reads every script.")
    return "\n".join(lines) + "\n"


def to_json(results) -> str:
    payload = []
    for r in results:
        payload.append(
            {
                "path": r.path,
                "kind": r.kind,
                "language": r.language,
                "label": r.label,
                "flagged": r.flagged,
                "flag_reasons": r.flag_reasons,
                "issues": [i.__dict__ for i in r.issues],
            }
        )
    return json.dumps(payload, indent=2)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Check scripts and repository files. See docs/automated-checks.md.")
    parser.add_argument("paths", nargs="*", help="files or folders to check. Default is every file in the repository")
    parser.add_argument("--changed-since", metavar="REF", help="only check files that changed since the common commit with REF")
    parser.add_argument("--root", default=None, help="repository root. Default is the current folder")
    parser.add_argument("--format", choices=["text", "github", "json"], default="text")
    args = parser.parse_args(argv)

    root = os.path.abspath(args.root or os.getcwd())
    rels = discover(root, args.paths, args.changed_since)
    results = check_files(root, rels)
    conflicts = case_conflict_issues(rels, tracked_files(root))
    for result in results:
        result.issues.extend(conflicts.get(result.path, []))
    issues = [i for r in results for i in r.issues]

    if args.format == "json":
        print(to_json(results))
    else:
        for issue in issues:
            print(format_issue(issue, args.format))
        errors = sum(1 for i in issues if i.severity == "error")
        flagged = [r for r in results if r.flagged]
        print(
            f"\nChecked {len(results)} files: {errors} errors, "
            f"{sum(1 for i in issues if i.severity == 'warning')} warnings, {len(flagged)} files flagged for a closer look."
        )
        if flagged:
            print("Flagged files need approval from a designated reviewer. See docs/automated-checks.md.")
    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_path and args.format == "github":
        with open(summary_path, "a", encoding="utf-8") as handle:
            handle.write(summarize(results))
    return 1 if any(i.severity == "error" for i in issues) else 0


if __name__ == "__main__":
    sys.exit(main())
