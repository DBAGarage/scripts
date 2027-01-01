"""Read and validate the comment header at the top of a script."""

from __future__ import annotations

import datetime
import re
from dataclasses import dataclass

import layout
from risk_scan import CATEGORIES

# Script file types and the comment style their header uses.
EXTENSIONS = {
    ".sql": "sql",
    ".ps1": "powershell",
    ".sh": "bash",
    ".py": "python",
}

# Header labels, in the order the templates list them.
FIELDS = [
    ("script name", "script_name"),
    ("author", "author"),
    ("contact", "contact"),
    ("description", "description"),
    ("language", "language"),
    ("supported versions", "supported_versions"),
    ("tested on", "tested_on"),
    ("safety label", "safety_label"),
    ("changes made", "changes_made"),
    ("required permissions", "required_permissions"),
    ("dependencies", "dependencies"),
    ("usage", "usage"),
    ("expected output", "expected_output"),
    ("risks", "risks"),
    ("original source", "original_source"),
    ("original license", "original_license"),
    ("last updated date", "last_updated"),
]
LABEL_TO_KEY = dict(FIELDS)
LABEL_TO_KEY["last updated"] = "last_updated"
LABEL_TO_KEY["license"] = "original_license"
KEY_TO_LABEL = {key: label for label, key in FIELDS}

REQUIRED = [key for _, key in FIELDS if key != "original_license"]

SAFETY_LABELS = {"read-only": "Read-only", "makes changes": "Makes changes"}

PLATFORM_WORDS = {
    "sql-server": re.compile(r"sql[\s-]*server|azure\s+sql|\bmssql\b", re.I),
    "postgres": re.compile(r"postgres", re.I),
}
PLATFORM_NAMES = {folder: info["name"] for folder, info in layout.PLATFORMS.items()}

# A whole value (or a whole line of it) in angle brackets is template text that was not filled in.
# Angle brackets inside a longer sentence are fine, for example "run it against <database name>".
PLACEHOLDER = re.compile(
    r"^\s*<[^<>@\n]*>\s*$|\bTODO\b|\bTBD\b|\bFIXME\b|\bXXX+\b|YYYY-MM-DD|@example\.(?:com|org|net)\b|\byour[ _-](?:name|email)\b",
    re.I | re.M,
)
EMAIL = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
HANDLE = re.compile(r"(?:^|[\s(])@[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})(?![\w@.])")

# Licenses that cannot be included in an MIT-licensed repository as they are.
INCOMPATIBLE_LICENSE = re.compile(
    r"\bA?L?GPL\b|\bGNU\b|all rights reserved|no[ -]redistribution|do not (?:copy|redistribute|share)|"
    r"\bproprietary\b|\bconfidential\b|internal use|non-?commercial|\bCC[ -]BY-(?:NC|ND|SA)\b|\bSSPL\b|\bBUSL\b",
    re.I,
)


@dataclass(frozen=True)
class Problem:
    code: str
    message: str
    line: int = 1
    field: str = ""


@dataclass
class Header:
    """What was read from a script header."""

    values: dict
    lines: dict
    first_line: int


def extract_header(text: str, ext: str):
    """Return (body, first_line) for the header comment, or None if there is not one."""
    text = text.lstrip("\ufeff")
    lines = text.split("\n")
    style = EXTENSIONS.get(ext)
    if style in {"sql", "powershell"}:
        opener, closer = ("/*", "*/") if style == "sql" else ("<#", "#>")
        idx = 0
        while idx < len(lines):
            stripped = lines[idx].strip()
            if not stripped or (style == "powershell" and stripped.lower().startswith("#requires")):
                idx += 1
                continue
            break
        if idx >= len(lines) or not lines[idx].lstrip().startswith(opener):
            return None
        joined = "\n".join(lines[idx:])
        start = joined.index(opener)
        end = joined.find(closer, start + len(opener))
        if end == -1:
            return None
        body = joined[start + len(opener) : end]
        return body, idx + 1 + joined.count("\n", 0, start)
    if style in {"bash", "python"}:
        idx = 0
        while idx < len(lines):
            stripped = lines[idx].strip()
            if not stripped or stripped.startswith("#!") or re.match(r"#.*coding[:=]", stripped):
                idx += 1
                continue
            break
        block = []
        first = idx + 1
        while idx < len(lines) and lines[idx].lstrip().startswith("#"):
            line = lines[idx].lstrip()[1:]
            block.append(line[1:] if line.startswith(" ") else line)
            idx += 1
        if not block:
            return None
        return "\n".join(block), first
    return None


_LABEL_LINE = re.compile(r"^(?P<indent>[ \t]*)(?P<label>[A-Za-z][A-Za-z ]{1,30}?)[ \t]*:[ \t]*(?P<value>.*)$")


def parse_fields(body: str, first_line: int):
    """Split a header body into fields. Returns (Header, duplicate_problems)."""
    values, lines, problems = {}, {}, []
    current = None
    for offset, raw in enumerate(body.split("\n")):
        line = raw.rstrip("\r")
        line = re.sub(r"^\s*\*(?!/)\s?", "", line) if re.match(r"^\s*\*(?!/)", line) else line
        match = _LABEL_LINE.match(line)
        indent = len(match.group("indent").replace("\t", "    ")) if match else 0
        key = LABEL_TO_KEY.get(match.group("label").strip().lower()) if match else None
        if match and key and indent <= 2:
            line_no = first_line + offset
            if key in values:
                problems.append(
                    Problem(
                        "header-duplicate",
                        f"The '{KEY_TO_LABEL[key].capitalize()}' field appears twice. Keep one of them.",
                        line_no,
                        key,
                    )
                )
                current = None
                continue
            values[key] = match.group("value").strip()
            lines[key] = line_no
            current = key
        elif current and line.strip():
            values[current] = (values[current] + "\n" + line.strip()).strip()
    return Header(values, lines, first_line), problems


def normalize_language(value: str):
    """Map the Language field to a scanner key, or None if it is not recognised."""
    v = value.strip().lower()
    if v in {"t-sql", "tsql", "transact-sql", "transact sql"}:
        return "tsql"
    if v.startswith(("postgresql", "postgres", "pl/pgsql", "plpgsql", "pgsql")):
        return "pgsql"
    if v in {"powershell", "power shell", "pwsh"}:
        return "powershell"
    if v == "bash":
        return "bash"
    if v == "python":
        return "python"
    return None


def expected_languages(ext: str, platform):
    if ext == ".sql":
        return {"sql-server": {"tsql"}, "postgres": {"pgsql"}}.get(platform, {"tsql", "pgsql"})
    return {".ps1": {"powershell"}, ".sh": {"bash"}, ".py": {"python"}}.get(ext, set())


LANGUAGE_HELP = "T-SQL, PostgreSQL SQL, PL/pgSQL, PowerShell, Bash or Python"


def parse_changes(value: str):
    """Return (categories, unknown_terms). 'None' gives an empty list."""
    cleaned = re.sub(r"\([^)]*\)", "", value)
    if re.fullmatch(r"\s*(none|n/?a|nothing)\.?\s*", cleaned, re.I):
        return [], []
    known = {c.lower(): c for c in CATEGORIES}
    aliases = {
        "permission": "permissions",
        "permission changes": "permissions",
        "permissions changes": "permissions",
        "configuration changes": "configuration",
        "config": "configuration",
        "dynamic sql or code": "dynamic SQL",
        "dynamic code": "dynamic SQL",
        "execute/exec": "execute",
        "exec": "execute",
    }
    found, unknown = [], []
    for term in re.split(r"[,;\n]|\band\b", cleaned):
        term = term.strip().strip(".").lower()
        if not term:
            continue
        name = known.get(term) or known.get(aliases.get(term, "").lower())
        if name:
            if name not in found:
                found.append(name)
        else:
            unknown.append(term)
    return found, unknown


def validate_header(header: Header, platform, ext: str, allow_placeholders: bool = False):
    """Return a list of Problems. An empty list means the header is complete."""
    problems = []
    values, lines = header.values, header.lines

    def problem(code, message, key=""):
        problems.append(Problem(code, message, lines.get(key, header.first_line), key))

    for key in REQUIRED:
        label = KEY_TO_LABEL[key].capitalize()
        if key not in values:
            problem("header-missing-field", f"The header is missing the '{label}' field. Add a line that starts with '{label}:'.")
    if allow_placeholders:
        return problems

    for key, value in values.items():
        label = KEY_TO_LABEL[key].capitalize()
        if not value.strip():
            problem("header-empty-field", f"The '{label}' field is empty. Fill it in, or write None if it does not apply.", key)
        elif PLACEHOLDER.search(value):
            found = PLACEHOLDER.search(value).group(0).strip()
            problem(
                "header-placeholder",
                f"The '{label}' field still has placeholder text ({found!r}). Replace it with real details.",
                key,
            )

    def value_of(key):
        v = values.get(key, "")
        return "" if PLACEHOLDER.search(v) else v

    name = value_of("script_name")
    if name and len(name) < 3:
        problem("header-script-name", "The script name is too short to be useful.", "script_name")
    if value_of("description") and len(value_of("description")) < 15:
        problem("header-description", "The description is very short. Say what the script does in a full sentence.", "description")

    language = value_of("language")
    if language:
        key = normalize_language(language)
        if key is None:
            problem("header-language", f"'{language}' is not a supported language. Use {LANGUAGE_HELP}.", "language")
        else:
            allowed = expected_languages(ext, platform)
            if allowed and key not in allowed:
                problem(
                    "header-language-mismatch",
                    f"The language is '{language}', but a {ext} file in this folder should be "
                    f"{' or '.join(sorted(allowed))}. Check the Language field and the folder.",
                    "language",
                )

    versions = value_of("supported_versions")
    if versions and platform in PLATFORM_WORDS:
        if not PLATFORM_WORDS[platform].search(versions) or not re.search(r"\d", versions):
            problem(
                "header-versions",
                f"'Supported versions' should name {PLATFORM_NAMES[platform]} and a version, for example "
                f"'{PLATFORM_NAMES[platform]} 2019 and later'.",
                "supported_versions",
            )
    tested = value_of("tested_on")
    if tested and not re.match(r"\s*not tested\b", tested, re.I):
        if platform in PLATFORM_WORDS and (not PLATFORM_WORDS[platform].search(tested) or not re.search(r"\d", tested)):
            problem(
                "header-tested",
                "'Tested on' should name the version you ran it on, for example "
                f"'{PLATFORM_NAMES[platform]} 2022'. If you did not test it, write 'Not tested' and say why.",
                "tested_on",
            )

    label = value_of("safety_label")
    declared = []
    if label:
        normalized = SAFETY_LABELS.get(label.strip().lower())
        if normalized is None:
            problem("header-safety-label", f"The safety label is '{label}'. Use exactly 'Read-only' or 'Makes changes'.", "safety_label")
        else:
            label = normalized
    changes = value_of("changes_made")
    if changes:
        declared, unknown = parse_changes(changes)
        if unknown:
            problem(
                "header-changes-made",
                f"'Changes made' has terms that are not recognised ({', '.join(unknown)}). "
                f"Use None, or a list from: {', '.join(CATEGORIES)}.",
                "changes_made",
            )
        elif label == "Read-only" and declared:
            problem(
                "header-changes-mismatch",
                "The safety label is Read-only, but 'Changes made' lists changes. Use None, or change the label to 'Makes changes'.",
                "changes_made",
            )
        elif label == "Makes changes" and not declared:
            problem(
                "header-changes-mismatch",
                "The safety label is 'Makes changes', so 'Changes made' must list what it changes, for example 'update, dynamic SQL'.",
                "changes_made",
            )

    contact = values.get("contact", "")
    if contact and not PLACEHOLDER.search(contact):
        if not (EMAIL.search(contact) or HANDLE.search(contact)):
            problem(
                "header-contact",
                "'Contact' needs an email address or a GitHub handle such as @yourname. "
                "A GitHub noreply address also works. Remember that it becomes public.",
                "contact",
            )

    updated = value_of("last_updated")
    if updated:
        try:
            date = datetime.date.fromisoformat(updated.strip())
            if date > datetime.date.today() + datetime.timedelta(days=1):
                problem("header-date", "The last updated date is in the future.", "last_updated")
        except ValueError:
            problem("header-date", f"'{updated}' is not a date. Use the format YYYY-MM-DD.", "last_updated")

    source = value_of("original_source")
    if source and not re.fullmatch(r"\s*(none|n/?a|not applicable|original work)\.?\s*", source, re.I):
        lic = value_of("original_license")
        if not lic:
            problem(
                "header-license-missing",
                "The script says it is adapted from another source, so 'Original license' is required.",
                "original_source",
            )
        elif INCOMPATIBLE_LICENSE.search(lic):
            problem(
                "header-license-incompatible",
                f"'{lic}' cannot be included in this MIT-licensed repository as it is. "
                "Ask the maintainers before you go further.",
                "original_license",
            )
    return problems


def catalog_entry(header: Header):
    """Normalized header values, used by the catalog listing."""
    v = header.values
    label = SAFETY_LABELS.get(v.get("safety_label", "").strip().lower(), v.get("safety_label", ""))
    changes, _ = parse_changes(v.get("changes_made", "")) if v.get("changes_made") else ([], [])
    return {
        "name": v.get("script_name", ""),
        "description": " ".join(v.get("description", "").split()),
        "language": v.get("language", ""),
        "supported_versions": v.get("supported_versions", ""),
        "tested_on": " ".join(v.get("tested_on", "").split()),
        "safety": label,
        "changes_made": changes,
        "required_permissions": " ".join(v.get("required_permissions", "").split()),
        "dependencies": " ".join(v.get("dependencies", "").split()),
        "author": v.get("author", ""),
        "updated": v.get("last_updated", ""),
    }
