"""Catch files and text that should never be committed to a public repository.

Two checks live here. The first rejects file names and types that usually hold
credentials, data or backups. The second looks inside text files for private
keys, known token formats, connection strings with a password and literal
passwords. Matches are reported by rule, line and column only. The matched
value is never printed, so a CI log cannot leak what the check found.
"""

from __future__ import annotations

import posixpath
import re
from dataclasses import dataclass

# ---------------------------------------------------------------------------
# File names and types
# ---------------------------------------------------------------------------

_EXACT_NAMES = {
    ".pgpass": "a PostgreSQL password file",
    "pgpass.conf": "a PostgreSQL password file",
    "pg_service.conf": "a PostgreSQL connection service file",
    ".pg_service.conf": "a PostgreSQL connection service file",
    ".netrc": "a login file",
    "_netrc": "a login file",
    ".htpasswd": "a password file",
    ".git-credentials": "a saved Git login",
    ".dockercfg": "a saved Docker login",
    ".npmrc": "a package manager login file",
    ".pypirc": "a package manager login file",
    "id_rsa": "an SSH private key",
    "id_dsa": "an SSH private key",
    "id_ecdsa": "an SSH private key",
    "id_ed25519": "an SSH private key",
    "web.config": "an application config file that often holds connection strings",
    "app.config": "an application config file that often holds connection strings",
    "credentials": "a credentials file",
    "credentials.json": "a credentials file",
    "secrets.json": "a secrets file",
    "secrets.yml": "a secrets file",
    "secrets.yaml": "a secrets file",
    "service-account.json": "a cloud service account key",
}

_SUFFIXES = {
    # credentials, keys and certificates
    ".pem": "a key or certificate",
    ".key": "a private key",
    ".pfx": "a certificate with a private key",
    ".p12": "a certificate with a private key",
    ".p8": "a private key",
    ".jks": "a Java keystore",
    ".keystore": "a Java keystore",
    ".ppk": "a PuTTY private key",
    ".kdbx": "a password manager database",
    ".gpg": "an encrypted file",
    ".crt": "a certificate",
    ".cer": "a certificate",
    ".der": "a certificate or key",
    ".csr": "a certificate request",
    ".udl": "a data link file that holds a connection string",
    ".pubxml": "a publish profile that can hold a password",
    ".publishsettings": "a publish profile that holds credentials",
    ".rdp": "a remote desktop file that names a server and user",
    ".ovpn": "a VPN profile",
    ".tfstate": "Terraform state, which holds secrets",
    ".tfvars": "Terraform variables, which often hold secrets",
    ".secret": "a secrets file",
    ".secrets": "a secrets file",
    ".token": "a token file",
    # backups, database files, dumps and exports
    ".bak": "a database backup",
    ".trn": "a transaction log backup",
    ".mdf": "a database file",
    ".ldf": "a database log file",
    ".ndf": "a database file",
    ".bacpac": "a database export with data",
    ".dacpac": "a database package that describes a real schema",
    ".dump": "a database dump",
    ".backup": "a database backup",
    ".sqlite": "a database file",
    ".sqlite3": "a database file",
    ".db": "a database file",
    ".mdb": "a database file",
    ".accdb": "a database file",
    ".dmp": "a memory or database dump",
    ".xel": "an Extended Events file, which holds real query data",
    ".trc": "a trace file, which holds real query data",
    ".sqlplan": "an execution plan, which can hold real values",
    ".csv": "a data export",
    ".tsv": "a data export",
    ".xls": "a spreadsheet export",
    ".xlsx": "a spreadsheet export",
    ".xlsm": "a spreadsheet export",
    ".parquet": "a data export",
    ".pcap": "a network capture",
    ".hprof": "a memory dump",
    # archives cannot be scanned
    ".zip": "an archive that cannot be scanned",
    ".7z": "an archive that cannot be scanned",
    ".rar": "an archive that cannot be scanned",
    ".tar": "an archive that cannot be scanned",
    ".gz": "an archive that cannot be scanned",
    ".tgz": "an archive that cannot be scanned",
    ".bz2": "an archive that cannot be scanned",
}

_PATTERNS = [
    (re.compile(r"^(?:\.env(?:\..+)?|.+\.env)$", re.I), "an environment file that usually holds secrets"),
    (re.compile(r"^appsettings.*\.json$", re.I), "an application settings file that often holds connection strings"),
    (re.compile(r"^connection[-_ ]?strings?(?:[-_.].*)?$", re.I), "a connection string file"),
]

FORBIDDEN_HELP = (
    "Remove it from the commit with 'git rm --cached <file>'. If it was ever pushed, "
    "treat anything inside it as exposed and rotate it."
)


def forbidden_path(path: str):
    """Return a short reason if this file name or type should not be committed."""
    name = posixpath.basename(path).lower()
    if name in _EXACT_NAMES:
        return _EXACT_NAMES[name]
    for pattern, reason in _PATTERNS:
        if pattern.match(name):
            return reason
    if name.endswith(".tfstate.backup"):
        return _SUFFIXES[".tfstate"]
    suffix = posixpath.splitext(name)[1]
    return _SUFFIXES.get(suffix)


# ---------------------------------------------------------------------------
# Text content
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class SecretFinding:
    rule: str
    line: int
    column: int
    message: str
    severity: str = "error"


_PLACEHOLDER_WORDS = {
    "",
    "password",
    "passwd",
    "pwd",
    "secret",
    "changeme",
    "change_me",
    "change-me",
    "yourpassword",
    "your_password",
    "your-password",
    "yourpasswordhere",
    "placeholder",
    "redacted",
    "example",
    "null",
    "none",
    "true",
    "false",
}


def is_placeholder(value: str) -> bool:
    """True for values that are clearly stand-ins, such as <password> or $env:PGPASSWORD."""
    v = value.strip().strip("'\"").strip()
    if v.lower() in _PLACEHOLDER_WORDS:
        return True
    if v[0] in "<{[$@%:?!":
        return True
    if re.fullmatch(r"[xX*.\-_#]+", v):
        return True
    if re.search(r"(?i)placeholder|redacted|changeme|replace[-_ ]?me|your[-_ ]?(?:own[-_ ]?)?(?:password|secret|key|token)|_here$", v):
        return True
    return False


def _not_placeholder(match):
    return not is_placeholder(match.group("value"))


_CONNECTION_HINT = re.compile(
    r"(?i)\b(?:server|data source|host|hostname|address|addr|database|initial catalog|user id|uid|username|port|provider|driver|dsn)\s*="
)


def _connection_string_password(match):
    # Only connection strings: a lone "password = something" in SQL is handled by other rules.
    return bool(_CONNECTION_HINT.search(match.string)) and not is_placeholder(match.group("value"))


# (rule id, regex, check, message). The regex groups named "value" hold the secret.
_RULES = [
    (
        "private-key",
        re.compile(r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY(?: BLOCK)?-----"),
        None,
        "contains a private key block",
    ),
    (
        "aws-access-key",
        re.compile(r"\b(?:AKIA|ASIA|ABIA|ACCA)[0-9A-Z]{16}\b"),
        None,
        "looks like an AWS access key ID",
    ),
    (
        "github-token",
        re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{50,})\b"),
        None,
        "looks like a GitHub token",
    ),
    (
        "slack-token",
        re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}\b"),
        None,
        "looks like a Slack token",
    ),
    (
        "google-api-key",
        re.compile(r"\bAIza[0-9A-Za-z_\-]{35}\b"),
        None,
        "looks like a Google API key",
    ),
    (
        "azure-key",
        re.compile(r"(?i)\b(?:AccountKey|SharedAccessKey)\s*=\s*(?P<value>[A-Za-z0-9+/]{30,}={0,2})"),
        _not_placeholder,
        "contains an Azure storage or service bus key",
    ),
    (
        "sas-token",
        re.compile(r"(?i)\bsv=\d{4}-\d{2}-\d{2}[^\s'\"]*[?&;]?sig=(?P<value>[A-Za-z0-9%+/=]{20,})"),
        None,
        "contains a shared access signature",
    ),
    (
        "jwt",
        re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}"),
        None,
        "looks like a JSON web token",
    ),
    (
        "url-password",
        re.compile(r"\b[a-z][a-z0-9+.\-]*://[^/\s:@'\"<>]+:(?P<value>[^/\s@'\"]+)@[^\s'\"]+", re.I),
        _not_placeholder,
        "has a password inside a URL or connection URI",
    ),
    (
        "connection-string-password",
        re.compile(r"(?i)\b(?:password|pwd)\s*=\s*(?P<value>\"[^\"]*\"|'[^']*'|[^;\s\"']+)"),
        _connection_string_password,
        "has a password inside a connection string",
    ),
    (
        "password-literal",
        re.compile(r"(?i)(?<![\w])(?:password|passwd|pwd)\b[\"']?\s*(?:=|:)\s*N?(?P<q>['\"])(?P<value>[^'\"\n]+)(?P=q)"),
        _not_placeholder,
        "sets a literal password",
    ),
    (
        "password-literal",
        re.compile(r"(?i)(?<![\w])(?:password|-password|identified\s+by)\s+N?(?P<q>['\"])(?P<value>[^'\"\n]+)(?P=q)"),
        _not_placeholder,
        "sets a literal password",
    ),
    (
        "secret-literal",
        re.compile(
            r"(?i)(?<![\w])(?:secret|client[_-]?secret|api[_-]?key|apikey|access[_-]?key|secret[_-]?key|auth[_-]?token|access[_-]?token)\b[\"']?\s*(?:=|:)\s*N?(?P<q>['\"])(?P<value>[^'\"\s]{8,})(?P=q)"
        ),
        _not_placeholder,
        "sets a literal secret or key",
    ),
    (
        "securestring-literal",
        re.compile(r"(?i)ConvertTo-SecureString\s+N?(?P<q>['\"])(?P<value>[^'\"\n]+)(?P=q)\s+-AsPlainText"),
        _not_placeholder,
        "turns a literal password into a secure string",
    ),
    (
        "pgpassword-literal",
        re.compile(r"\bPGPASSWORD\s*=\s*(?P<q>['\"]?)(?P<value>[^\s'\";]+)(?P=q)"),
        _not_placeholder,
        "sets PGPASSWORD to a literal value",
    ),
    (
        "sqlcmd-password",
        re.compile(r"(?i)\bsqlcmd\b[^\n]*\s-P\s*(?P<value>[^\s'\"]+)"),
        _not_placeholder,
        "passes a literal password to sqlcmd",
    ),
]

_WARNINGS = [
    (
        "internal-address",
        re.compile(r"\b(?:10\.\d{1,3}|192\.168|172\.(?:1[6-9]|2\d|3[01]))\.\d{1,3}\.\d{1,3}\b"),
        "looks like an internal IP address. Use a placeholder such as myserver instead.",
    ),
    (
        "internal-address",
        re.compile(r"\\\\[A-Za-z0-9_.\-]+\\[A-Za-z0-9_$.\-]+"),
        "looks like a network share path. Use a placeholder instead of a real server name.",
    ),
    (
        "internal-address",
        re.compile(r"\b[A-Za-z0-9\-]+\.(?:corp|internal|intra|lan|local)\b", re.I),
        "looks like an internal host name. Use a placeholder such as myserver instead.",
    ),
]


def scan_secrets(text: str) -> list[SecretFinding]:
    findings = []
    for number, line in enumerate(text.splitlines(), start=1):
        if len(line) > 5000:
            line = line[:5000]
        for rule, regex, check, message in _RULES:
            for match in regex.finditer(line):
                if check is None or check(match):
                    findings.append(SecretFinding(rule, number, match.start() + 1, message))
        for rule, regex, message in _WARNINGS:
            match = regex.search(line)
            if match:
                findings.append(SecretFinding(rule, number, match.start() + 1, message, "warning"))
    # One finding per rule and line is enough.
    unique = {}
    for f in findings:
        unique.setdefault((f.rule, f.line, f.severity), f)
    return sorted(unique.values(), key=lambda f: (f.line, f.column, f.rule))
