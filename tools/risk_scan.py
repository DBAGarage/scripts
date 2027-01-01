"""Find potentially risky operations in a script.

This is a keyword scan that understands comments, strings and quoted names. It
is not a parser and it never runs the script. A clean result does not prove a
script is safe, and a finding does not prove it is unsafe. Findings tell a
human reviewer where to look first.

SQL (T-SQL and PostgreSQL) is tokenized, so keywords inside comments, strings
and quoted identifiers are ignored. PowerShell, Bash and Python are checked
with patterns only, and the report says so.
"""

from __future__ import annotations

import bisect
import re
from dataclasses import dataclass

# Categories a script can declare on its "Changes made" line.
CATEGORIES = (
    "insert",
    "update",
    "delete",
    "merge",
    "create",
    "alter",
    "drop",
    "truncate",
    "permissions",
    "configuration",
    "maintenance",
    "os commands",
    "dynamic SQL",
    "execute",
    "external access",
    "other",
)

# A Read-only script must not contain these.
HARD_CATEGORIES = frozenset(
    {
        "insert",
        "update",
        "delete",
        "merge",
        "create",
        "alter",
        "drop",
        "truncate",
        "permissions",
        "configuration",
        "maintenance",
        "os commands",
        "other",
    }
)

# These need a closer look but do not always change anything.
SOFT_CATEGORIES = frozenset({"dynamic SQL", "execute", "external access"})

LANGUAGE_DIALECT = {"tsql": "tsql", "pgsql": "pg"}


class ScanError(Exception):
    """The file could not be scanned, for example because a string never ends."""

    def __init__(self, message: str, line: int = 1):
        super().__init__(message)
        self.line = line


@dataclass(frozen=True)
class Finding:
    operation: str
    categories: tuple
    line: int
    column: int
    note: str = ""
    in_string: bool = False


class LineIndex:
    def __init__(self, text: str):
        self.starts = [0]
        for match in re.finditer("\n", text):
            self.starts.append(match.end())

    def locate(self, pos: int):
        index = bisect.bisect_right(self.starts, pos) - 1
        return index + 1, pos - self.starts[index] + 1

    def line_start(self, pos: int) -> int:
        return self.starts[bisect.bisect_right(self.starts, pos) - 1]


# ---------------------------------------------------------------------------
# SQL tokenizer
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Tok:
    kind: str  # word, qid, str, num, punct, dollar_open, dollar_close
    text: str
    pos: int


_DOLLAR_TAG = re.compile(r"\$([^\W\d]\w*)?\$", re.UNICODE)


def _word_start(ch: str, dialect: str) -> bool:
    return ch.isalpha() or ch == "_" or (dialect == "tsql" and ch in "#@")


def _word_char(ch: str, dialect: str) -> bool:
    return ch.isalnum() or ch in "_$" or (dialect == "tsql" and ch in "#@")


def tokenize_sql(text: str, dialect: str, index: LineIndex, start: int = 0, end=None):
    end = len(text) if end is None else end
    i = start
    while i < end:
        ch = text[i]
        if ch in " \t\r\n\f\v\ufeff":
            i += 1
            continue
        two = text[i : i + 2]
        if two == "--":
            nl = text.find("\n", i)
            i = end if nl == -1 or nl > end else nl + 1
            continue
        if two == "/*":
            depth, j = 1, i + 2
            while j < end and depth:
                if text[j : j + 2] == "/*":
                    depth += 1
                    j += 2
                elif text[j : j + 2] == "*/":
                    depth -= 1
                    j += 2
                else:
                    j += 1
            if depth:
                raise ScanError("unterminated block comment", index.locate(i)[0])
            i = j
            continue
        if ch == "'":
            content, i_next = _read_string(text, i, end, False, index)
            yield Tok("str", content, i)
            i = i_next
            continue
        if ch == '"' or (ch == "[" and dialect == "tsql"):
            close = '"' if ch == '"' else "]"
            j = i + 1
            while True:
                if j >= end:
                    raise ScanError("unterminated quoted identifier", index.locate(i)[0])
                if text[j] == close:
                    if text[j + 1 : j + 2] == close:
                        j += 2
                        continue
                    break
                j += 1
            yield Tok("qid", text[i + 1 : j], i)
            i = j + 1
            continue
        if ch == "$" and dialect == "pg":
            match = _DOLLAR_TAG.match(text, i, end)
            if match:
                tag = match.group(0)
                body_start = match.end()
                close_at = text.find(tag, body_start, end)
                if close_at == -1:
                    raise ScanError("unterminated dollar-quoted string", index.locate(i)[0])
                yield Tok("dollar_open", tag, i)
                yield from tokenize_sql(text, dialect, index, body_start, close_at)
                yield Tok("dollar_close", tag, close_at)
                i = close_at + len(tag)
                continue
        if _word_start(ch, dialect):
            j = i + 1
            while j < end and _word_char(text[j], dialect):
                j += 1
            word = text[i:j]
            if j < end and text[j] == "'" and word.lower() in {"n", "e", "b", "x", "u"}:
                content, i_next = _read_string(text, j, end, word.lower() == "e", index)
                yield Tok("str", content, i)
                i = i_next
                continue
            yield Tok("word", word, i)
            i = j
            continue
        if ch.isdigit():
            j = i + 1
            while j < end and (text[j].isalnum() or text[j] in "._"):
                j += 1
            yield Tok("num", text[i:j], i)
            i = j
            continue
        yield Tok("punct", ch, i)
        i += 1


def _read_string(text: str, quote_at: int, end: int, backslash: bool, index: LineIndex):
    j = quote_at + 1
    while j < end:
        ch = text[j]
        if backslash and ch == "\\":
            j += 2
            continue
        if ch == "'":
            if text[j + 1 : j + 2] == "'":
                j += 2
                continue
            return text[quote_at + 1 : j], j + 1
        j += 1
    raise ScanError("unterminated string", index.locate(quote_at)[0])


# ---------------------------------------------------------------------------
# SQL scanner
# ---------------------------------------------------------------------------

_PREV_EXEMPT = {"on", "for", "of", "before", "after", "or", "key", "instead"}
_READ_ONLY_DBCC = {
    "show_statistics",
    "sqlperf",
    "inputbuffer",
    "outputbuffer",
    "opentran",
    "useroptions",
    "tracestatus",
    "loginfo",
    "showfilestats",
    "page",
    "memorystatus",
}
_CREATE_MODIFIERS = {
    "or",
    "replace",
    "alter",
    "global",
    "local",
    "temp",
    "temporary",
    "unique",
    "clustered",
    "nonclustered",
    "columnstore",
    "unlogged",
    "materialized",
    "recursive",
    "xml",
    "spatial",
    "definer",
}
_PERMISSION_OBJECTS = {"login", "user", "role", "group"}

_PROC_DYNAMIC = {"sp_executesql", "sp_msforeachdb", "sp_msforeachtable", "sp_msforeach_worker"}
_PROC_OS = {
    "xp_cmdshell",
    "sp_oacreate",
    "sp_oamethod",
    "sp_oasetproperty",
    "sp_oadestroy",
    "sp_oagetproperty",
    "sp_oageterrorinfo",
    "sp_oastop",
    "xp_regwrite",
    "xp_regdeletevalue",
    "xp_regdeletekey",
    "xp_regaddmultistring",
    "xp_regremovemultistring",
    "xp_instance_regwrite",
    "xp_instance_regdeletevalue",
    "xp_instance_regdeletekey",
    "xp_servicecontrol",
}
_PROC_EXTERNAL = {
    "xp_regread",
    "xp_instance_regread",
    "xp_dirtree",
    "xp_fileexist",
    "xp_subdirs",
}
_PROC_PERMISSIONS = {
    "sp_addrolemember",
    "sp_droprolemember",
    "sp_addsrvrolemember",
    "sp_dropsrvrolemember",
    "sp_addlogin",
    "sp_droplogin",
    "sp_adduser",
    "sp_dropuser",
    "sp_grantdbaccess",
    "sp_revokedbaccess",
    "sp_password",
    "sp_change_users_login",
    "sp_defaultdb",
    "sp_defaultlanguage",
}
_PROC_CHANGES = re.compile(
    r"^sp_(add|attach|change|create|cycle|delete|detach|drop|kill|recompile|refresh|rename|"
    r"replace|reset|set|start|stop|update|autostats|dboption|serveroption)\w*$"
)

_PG_FUNCTIONS = {
    "pg_terminate_backend": ("maintenance",),
    "pg_cancel_backend": ("maintenance",),
    "pg_reload_conf": ("configuration",),
    "pg_rotate_logfile": ("maintenance",),
    "pg_switch_wal": ("maintenance",),
    "pg_switch_xlog": ("maintenance",),
    "pg_create_restore_point": ("maintenance",),
    "pg_backup_start": ("maintenance",),
    "pg_backup_stop": ("maintenance",),
    "pg_start_backup": ("maintenance",),
    "pg_stop_backup": ("maintenance",),
    "pg_stat_reset": ("maintenance",),
    "pg_stat_reset_shared": ("maintenance",),
    "pg_stat_reset_single_table_counters": ("maintenance",),
    "pg_stat_reset_single_function_counters": ("maintenance",),
    "pg_stat_statements_reset": ("maintenance",),
    "pg_drop_replication_slot": ("maintenance",),
    "pg_create_physical_replication_slot": ("maintenance",),
    "pg_create_logical_replication_slot": ("maintenance",),
    "pg_replication_slot_advance": ("maintenance",),
    "pg_promote": ("maintenance",),
    "pg_wal_replay_pause": ("maintenance",),
    "pg_wal_replay_resume": ("maintenance",),
    "nextval": ("other",),
    "setval": ("other",),
    "lo_import": ("external access",),
    "lo_export": ("external access",),
    "lo_unlink": ("other",),
    "pg_read_file": ("external access",),
    "pg_read_binary_file": ("external access",),
    "pg_ls_dir": ("external access",),
    "pg_stat_file": ("external access",),
    "dblink": ("external access",),
    "dblink_exec": ("external access",),
    "dblink_connect": ("external access",),
}

# psql backslash commands and SQLCMD colon commands are client side, not SQL.
_PSQL_META = {
    "!": ("os commands",),
    "gexec": ("dynamic SQL",),
    "copy": ("external access",),
    "i": ("external access",),
    "ir": ("external access",),
    "include": ("external access",),
    "o": ("external access",),
    "out": ("external access",),
    "w": ("external access",),
    "write": ("external access",),
    "lo_import": ("external access",),
    "lo_export": ("external access",),
}
_SQLCMD_META = {
    "r": ("external access",),
    "connect": ("external access",),
    "!": ("os commands",),
}


class _SqlScanner:
    def __init__(self, text: str, dialect: str):
        self.text = text
        self.dialect = dialect
        self.index = LineIndex(text)
        self.toks = list(tokenize_sql(text, dialect, self.index))
        self.findings: list[Finding] = []
        self.temp_names: set[str] = set()
        self.in_priv = False
        self.dollar_depth = 0
        self.skip_words_until = 0

    # -- token helpers ------------------------------------------------------
    def tok(self, i):
        return self.toks[i] if 0 <= i < len(self.toks) else None

    def word(self, i) -> str:
        t = self.tok(i)
        return t.text.lower() if t is not None and t.kind == "word" else ""

    def prev_text(self, i) -> str:
        t = self.tok(i - 1)
        if t is None:
            return ""
        return t.text.lower() if t.kind in {"word", "punct"} else ""

    def is_punct(self, i, ch) -> bool:
        t = self.tok(i)
        return t is not None and t.kind == "punct" and t.text == ch

    def skip_parens(self, i) -> int:
        depth = 0
        j = i
        while j < len(self.toks):
            if self.is_punct(j, "("):
                depth += 1
            elif self.is_punct(j, ")"):
                depth -= 1
                if depth == 0:
                    return j
            j += 1
        return len(self.toks) - 1

    def read_name(self, i):
        """Read a dotted name. Returns (parts, index after the name)."""
        parts = []
        j = i
        while True:
            t = self.tok(j)
            if t is None or t.kind not in {"word", "qid"}:
                break
            parts.append(t.text)
            j += 1
            if self.is_punct(j, "."):
                while self.is_punct(j, "."):
                    j += 1
                continue
            break
        return parts, j

    def stmt_has_before(self, i, words, limit=12) -> bool:
        j = i - 1
        while j >= 0 and i - j <= limit:
            if self.is_punct(j, ";"):
                return False
            if self.word(j) in words:
                return True
            j -= 1
        return False

    def is_temp(self, parts) -> bool:
        """Temporary tables and table variables are scratch space, not changes."""
        if not parts:
            return False
        last = parts[-1]
        if self.dialect == "tsql":
            return (last.startswith("#") and not last.startswith("##")) or last.startswith("@")
        return parts[0].lower() == "pg_temp" or last.lower() in self.temp_names

    def add(self, i, operation, categories, note=""):
        ln, col = self.index.locate(self.toks[i].pos)
        self.findings.append(Finding(operation, tuple(categories), ln, col, note))

    # -- main loop ----------------------------------------------------------
    def run(self) -> list[Finding]:
        for i, tok in enumerate(self.toks):
            if tok.kind == "dollar_open":
                self.dollar_depth += 1
            elif tok.kind == "dollar_close":
                self.dollar_depth -= 1
            elif tok.kind == "str":
                self.scan_string(tok)
            elif tok.kind == "punct":
                if tok.text == ";":
                    self.in_priv = False
                elif tok.text in {"\\", ":"}:
                    self.meta_command(i, tok)
            elif tok.kind == "word":
                if tok.pos < self.skip_words_until or self.is_client_variable(tok):
                    continue
                self.word_rule(i, tok)
        return self.findings

    def scan_string(self, tok):
        ln, col = self.index.locate(tok.pos)
        for op, cats, offset in scan_string_statements(tok.text):
            self.findings.append(
                Finding(
                    op,
                    cats,
                    ln + tok.text.count("\n", 0, offset),
                    col,
                    "inside a string, so it may be dynamic SQL",
                    True,
                )
            )

    def meta_command(self, i, tok):
        if (tok.text == "\\") != (self.dialect == "pg"):
            return
        nxt = self.tok(i + 1)
        adjacent = nxt is not None and nxt.pos == tok.pos + 1 and nxt.kind in {"word", "punct"}
        if not adjacent:
            return
        at_line_start = not self.text[self.index.line_start(tok.pos) : tok.pos].strip()
        name = nxt.text.lower()
        if not at_line_start:
            # psql lets a query and \gexec share a line, and \gexec runs every row of the result.
            if tok.text == "\\" and name == "gexec":
                self.add(i, "\\gexec", _PSQL_META["gexec"], "client-side command, not SQL")
            return
        if nxt.kind == "word":
            # The rest of the line belongs to the client command, so its words are not SQL.
            end = self.text.find("\n", tok.pos)
            self.skip_words_until = len(self.text) if end == -1 else end
        table = _PSQL_META if tok.text == "\\" else _SQLCMD_META
        if name in table:
            self.add(i, tok.text + name, table[name], "client-side command, not SQL")

    def is_client_variable(self, tok) -> bool:
        """psql :name and SQLCMD $(name) are client variables, not keywords."""
        before = self.text[max(0, tok.pos - 2) : tok.pos]
        if self.dialect == "pg":
            return before.endswith(":")
        return before == "$("

    def word_rule(self, i, tok):
        w = tok.text.lower()
        if self.in_priv and w in {"on", "to", "from"}:
            self.in_priv = False
        handler = getattr(self, "_w_" + w, None) if w.isidentifier() else None
        if handler is not None:
            handler(i)
        if self.dialect == "tsql":
            if w.startswith(("sp_", "xp_")):
                self.proc_rule(i, w)
            elif w in {"openrowset", "openquery", "opendatasource"}:
                self.add(i, w.upper(), ("external access",))
        elif w in _PG_FUNCTIONS and self.is_punct(i + 1, "("):
            self.add(i, w + "()", _PG_FUNCTIONS[w])

    # -- keyword rules ------------------------------------------------------
    def _target(self, i, skip=()):
        j = i + 1
        while True:
            t = self.word(j)
            if t in skip:
                j += 1
                continue
            if t == "top" and self.is_punct(j + 1, "("):
                j = self.skip_parens(j + 1) + 1
                if self.word(j) == "percent":
                    j += 1
                continue
            break
        parts, _ = self.read_name(j)
        return parts

    def _exempt_dml(self, i) -> bool:
        # FOR UPDATE, ON DELETE CASCADE, AFTER INSERT OR UPDATE and privilege lists
        # are not statements that change data.
        return self.in_priv or self.prev_text(i) in _PREV_EXEMPT

    def _w_insert(self, i):
        if self.prev_text(i) == "bulk":
            self.add(i - 1, "BULK INSERT", ("insert", "external access"))
            return
        if self._exempt_dml(i):
            return
        if self.is_temp(self._target(i, {"into", "overwrite"})):
            return
        self.add(i, "INSERT", ("insert",))

    def _w_update(self, i):
        if self._exempt_dml(i):
            return
        if self.word(i + 1) == "statistics":
            self.add(i, "UPDATE STATISTICS", ("update",))
            return
        if self.dialect == "tsql" and self.is_punct(i + 1, "("):
            return  # the UPDATE(column) test used inside triggers
        if self.is_temp(self._target(i, {"only"})):
            return
        self.add(i, "UPDATE", ("update",))

    def _w_delete(self, i):
        if self._exempt_dml(i):
            return
        if self.is_temp(self._target(i, {"from", "only"})):
            return
        self.add(i, "DELETE", ("delete",))

    def _w_merge(self, i):
        if self.word(i + 1) in {"join", "union", "loop", "hash"}:
            return  # a join hint such as OPTION (MERGE JOIN)
        if self._exempt_dml(i):
            return
        if self.is_temp(self._target(i, {"into"})):
            return
        self.add(i, "MERGE", ("merge",))

    def _w_truncate(self, i):
        if self.in_priv:
            return
        if self.is_temp(self._target(i, {"table", "only"})):
            return
        self.add(i, "TRUNCATE", ("truncate",))

    def _w_drop(self, i):
        if self.in_priv:
            return
        obj = self.word(i + 1)
        if obj == "table" and self.is_temp(self._target(i, {"table", "if", "exists"})):
            return
        cats = ["drop"]
        if obj in _PERMISSION_OBJECTS or (obj == "server" and self.word(i + 2) == "role"):
            cats.append("permissions")
        self.add(i, ("DROP " + obj.upper()) if obj else "DROP", cats)

    def _w_create(self, i):
        if self.in_priv:
            return
        j, temp = i + 1, False
        while self.word(j) in _CREATE_MODIFIERS:
            if self.word(j) in {"temp", "temporary"}:
                temp = True
            j += 1
        obj = self.word(j)
        name_at = j + 1 + (3 if self.word(j + 1) == "if" else 0)
        if temp:
            if obj == "table":
                parts, _ = self.read_name(name_at)
                if parts:
                    self.temp_names.add(parts[-1].lower())
            return
        if obj == "table" and self.is_temp(self.read_name(name_at)[0]):
            return
        if obj == "index":
            k = j + 1
            while k < min(len(self.toks), j + 15) and self.word(k) != "on":
                k += 1
            if self.word(k) == "on" and self.is_temp(self.read_name(k + 1)[0]):
                return
        cats = ["create"]
        if obj in _PERMISSION_OBJECTS or (obj in {"server", "application"} and self.word(j + 1) == "role"):
            cats.append("permissions")
        if obj in {"assembly", "extension"}:
            cats.append("external access")
        self.add(i, ("CREATE " + obj.upper()) if obj else "CREATE", cats)

    def _w_alter(self, i):
        if self.in_priv:
            return
        obj, nxt = self.word(i + 1), self.word(i + 2)
        if obj == "table" and self.is_temp(self._target(i, {"table", "only", "if", "exists"})):
            return
        cats = ["alter"]
        if obj in _PERMISSION_OBJECTS or (obj in {"server", "application"} and nxt == "role"):
            cats.append("permissions")
        if obj == "default" and nxt == "privileges":
            cats.append("permissions")
        if obj == "system" or (obj == "server" and nxt == "configuration"):
            cats = ["configuration"]
        if obj == "database" and nxt == "scoped" and self.word(i + 3) == "configuration":
            cats = ["configuration"]
        self.add(i, ("ALTER " + obj.upper()) if obj else "ALTER", cats)

    def _privilege(self, i, label):
        if self.word(i + 1) == "option" or self.prev_text(i) == "with":
            return  # WITH GRANT OPTION is part of a GRANT that is already reported
        self.add(i, label, ("permissions",))
        self.in_priv = True

    def _w_grant(self, i):
        self._privilege(i, "GRANT")

    def _w_revoke(self, i):
        self._privilege(i, "REVOKE")

    def _w_deny(self, i):
        if self.dialect == "tsql":
            self._privilege(i, "DENY")

    def _exec(self, i):
        nxt = self.tok(i + 1)
        if nxt is None:
            return
        if self.dialect == "pg":
            if self.word(i + 1) in {"function", "procedure"}:
                return  # EXECUTE FUNCTION inside CREATE TRIGGER
            dynamic = self.dollar_depth > 0 or nxt.kind == "str" or self.word(i + 1) == "format"
            if dynamic:
                self.add(i, "EXECUTE (dynamic)", ("dynamic SQL",))
            else:
                self.add(i, "EXECUTE", ("execute",))
            return
        if self.word(i + 1) == "as":
            self.add(i, "EXECUTE AS", ("execute",))
        elif nxt.kind == "str" or (nxt.kind == "punct" and nxt.text == "("):
            self.add(i, "EXEC (dynamic)", ("dynamic SQL",))
        elif nxt.kind == "word" and nxt.text.startswith("@"):
            if self.is_punct(i + 2, "="):
                self.add(i, "EXEC", ("execute",))
            else:
                self.add(i, "EXEC (dynamic)", ("dynamic SQL",))
        elif nxt.kind in {"word", "qid"}:
            parts, _ = self.read_name(i + 1)
            if parts and parts[-1].lower() == "sp_executesql":
                return  # reported as dynamic SQL when the procedure name is read
            self.add(i, "EXEC " + ".".join(parts), ("execute",))

    def _w_exec(self, i):
        if self.dialect == "tsql":
            self._exec(i)

    def _w_execute(self, i):
        self._exec(i)

    def _w_call(self, i):
        if self.dialect == "pg" and self.word(i + 1):
            self.add(i, "CALL", ("execute",))

    def _w_do(self, i):
        if self.dialect != "pg":
            return
        nxt = self.tok(i + 1)
        if nxt is not None and (nxt.kind in {"dollar_open", "str"} or self.word(i + 1) == "language"):
            self.add(i, "DO", ("execute",), "anonymous code block")

    def _w_dbcc(self, i):
        if self.dialect != "tsql":
            return
        cmd = self.word(i + 1)
        if cmd in _READ_ONLY_DBCC:
            return
        if cmd.startswith("check") and cmd != "checkident":
            self.add(i, "DBCC " + cmd.upper(), ("execute",), "can use a lot of resources")
        else:
            self.add(i, "DBCC " + cmd.upper(), ("maintenance",))

    def _w_reconfigure(self, i):
        if self.dialect == "tsql":
            self.add(i, "RECONFIGURE", ("configuration",))

    def _w_kill(self, i):
        nxt = self.tok(i + 1)
        if self.dialect == "tsql" and nxt is not None and nxt.kind in {"num", "word", "str"}:
            self.add(i, "KILL", ("maintenance",))

    def _w_backup(self, i):
        if self.dialect == "tsql" and self.word(i + 1) in {"database", "log", "certificate", "master", "service"}:
            self.add(i, "BACKUP", ("maintenance",))

    def _w_restore(self, i):
        if self.dialect != "tsql":
            return
        nxt = self.word(i + 1)
        if nxt in {"headeronly", "filelistonly", "labelonly", "verifyonly"}:
            self.add(i, "RESTORE " + nxt.upper(), ("external access",))
        elif nxt in {"database", "log"}:
            self.add(i, "RESTORE", ("maintenance",))

    def _w_shutdown(self, i):
        if self.dialect == "tsql":
            self.add(i, "SHUTDOWN", ("maintenance",))

    def _w_checkpoint(self, i):
        if self.prev_text(i) in {"", ";"}:
            self.add(i, "CHECKPOINT", ("maintenance",))

    def _w_vacuum(self, i):
        if self.dialect == "pg":
            self.add(i, "VACUUM", ("maintenance",))

    def _w_reindex(self, i):
        if self.dialect == "pg":
            self.add(i, "REINDEX", ("maintenance",))

    def _w_cluster(self, i):
        if self.dialect == "pg" and not self.is_punct(i + 1, "(") and self.prev_text(i) in {"", ";"}:
            self.add(i, "CLUSTER", ("maintenance",))

    def _w_analyze(self, i):
        # EXPLAIN ANALYZE runs the statement it explains, and that statement is scanned on its own.
        if self.dialect == "pg" and self.prev_text(i) in {"", ";"} and not self.stmt_has_before(i, {"explain"}):
            self.add(i, "ANALYZE", ("maintenance",))

    _w_analyse = _w_analyze

    def _w_refresh(self, i):
        if self.dialect == "pg" and self.word(i + 1) == "materialized":
            self.add(i, "REFRESH MATERIALIZED VIEW", ("maintenance",))

    def _w_lock(self, i):
        if self.dialect == "pg" and self.word(i + 1) == "table" and self.prev_text(i) in {"", ";"}:
            self.add(i, "LOCK TABLE", ("maintenance",))

    def _w_comment(self, i):
        if self.dialect == "pg" and self.word(i + 1) == "on":
            self.add(i, "COMMENT ON", ("alter",))

    def _w_reassign(self, i):
        if self.dialect == "pg" and self.word(i + 1) == "owned":
            self.add(i, "REASSIGN OWNED", ("alter", "permissions"))

    def _w_copy(self, i):
        if self.dialect != "pg" or self.prev_text(i) not in {"", ";"}:
            return
        j, depth, cats = i + 1, 0, []
        while j < len(self.toks) and not self.is_punct(j, ";") and j < i + 60:
            if self.is_punct(j, "("):
                depth += 1
            elif self.is_punct(j, ")"):
                depth -= 1
            elif depth == 0 and self.word(j) == "program":
                cats.append("os commands")
            elif depth == 0 and self.word(j) == "from":
                cats.append("insert")
                if self.word(j + 1) != "stdin":
                    cats.append("external access")
            elif depth == 0 and self.word(j) == "to" and self.word(j + 1) != "stdout":
                cats.append("external access")
            j += 1
        if cats:
            self.add(i, "COPY", tuple(dict.fromkeys(cats)))

    def _w_into(self, i):
        if self.dialect != "tsql" or self.stmt_has_before(i, {"insert", "merge", "bulk"}):
            return
        parts, _ = self.read_name(i + 1)
        if not parts or self.is_temp(parts):
            return
        self.add(i, "SELECT INTO", ("create",))

    def proc_rule(self, i, name):
        if name in _PROC_DYNAMIC:
            self.add(i, name, ("dynamic SQL",))
        elif name == "sp_configure":
            self.add(i, name, ("configuration",))
        elif name in _PROC_OS:
            self.add(i, name, ("os commands",))
        elif name in _PROC_EXTERNAL:
            self.add(i, name, ("external access",))
        elif name in _PROC_PERMISSIONS:
            self.add(i, name, ("permissions",))
        elif _PROC_CHANGES.match(name):
            self.add(i, name, ("other",), "system procedure that changes state")


# SQL statements written inside a string. The patterns describe whole statement
# shapes so an ordinary message such as 'Update complete' is not flagged.
_SQL_IN_STRING = [
    ("INSERT", ("insert",), r"insert\s+into\s+\S"),
    ("UPDATE", ("update",), r"update\s+(?:only\s+)?[^\s;]+\s+set\b"),
    ("DELETE", ("delete",), r"delete\s+(?:from\s+\S|\S+\s+from\s)"),
    ("MERGE", ("merge",), r"merge\s+(?:into\s+)?\S+\s+(?:as\s+\w+\s+)?using\b"),
    ("TRUNCATE", ("truncate",), r"truncate\s+table\s+\S"),
    (
        "DROP",
        ("drop",),
        r"drop\s+(?:table|database|index|view|procedure|proc|function|schema|login|user|role|trigger|type|sequence|extension|statistics|assembly|credential)\b",
    ),
    (
        "ALTER",
        ("alter",),
        r"alter\s+(?:table|database|index|view|procedure|proc|function|schema|login|user|role|trigger|type|sequence|extension|authorization)\b",
    ),
    ("ALTER SYSTEM", ("configuration",), r"alter\s+system\b"),
    (
        "CREATE",
        ("create",),
        r"create\s+(?:or\s+(?:alter|replace)\s+)?(?:unique\s+)?(?:clustered\s+|nonclustered\s+)?(?:table|database|index|view|procedure|proc|function|schema|login|user|role|trigger|type|sequence|extension|assembly)\b",
    ),
    ("GRANT/REVOKE/DENY", ("permissions",), r"(?:grant|revoke|deny)\s+[\w ,]+?\s+(?:on|to|from)\s+\S"),
    ("EXEC", ("execute",), r"exec(?:ute)?\s+(?:sp_\w+|xp_\w+|\w+\.\w+|@\w+|\()"),
    ("RECONFIGURE", ("configuration",), r"reconfigure\b"),
    (
        "DBCC",
        ("maintenance",),
        r"dbcc\s+(?!show_statistics|sqlperf|inputbuffer|outputbuffer|opentran|useroptions|tracestatus|loginfo|check)\w+",
    ),
    ("KILL", ("maintenance",), r"kill\s+(?:\d+|@\w+)"),
    ("BACKUP", ("maintenance",), r"backup\s+(?:database|log)\s+\S"),
    ("RESTORE", ("maintenance",), r"restore\s+(?:database|log)\s+\S"),
    ("VACUUM", ("maintenance",), r"vacuum\s+(?:full|freeze|verbose|analyze)\b"),
    ("REINDEX", ("maintenance",), r"reindex\s+(?:table|index|schema|database|system)\b"),
]
_SQL_IN_STRING_ANYWHERE = [
    ("xp_cmdshell", ("os commands",), r"\bxp_cmdshell\b"),
    ("sp_configure", ("configuration",), r"\bsp_configure\b"),
    ("sp_executesql", ("dynamic SQL",), r"\bsp_executesql\b"),
]


def _compile_string_patterns(start: str):
    compiled = [
        (op, cats, re.compile(start + "(" + pattern + ")", re.I)) for op, cats, pattern in _SQL_IN_STRING
    ]
    compiled += [(op, cats, re.compile("(" + pattern + ")", re.I)) for op, cats, pattern in _SQL_IN_STRING_ANYWHERE]
    return compiled


# Inside a string the statement starts the text, a line, or follows a semicolon.
_STRICT_PATTERNS = _compile_string_patterns(r"(?:^|[;\n])[ \t]*")
# In Bash and Python the SQL sits in quotes, so a quote or bracket can start it too.
_LOOSE_PATTERNS = _compile_string_patterns(r"(?:^|[;\n\"'`(])[ \t]*")


def scan_string_statements(content: str, loose: bool = False):
    """Yield (operation, categories, offset) for SQL statements found in text."""
    seen = set()
    for op, cats, pattern in _LOOSE_PATTERNS if loose else _STRICT_PATTERNS:
        for match in pattern.finditer(content):
            offset = match.start(1)
            if (op, offset) not in seen:
                seen.add((op, offset))
                yield op, cats, offset


def scan_sql(text: str, dialect: str) -> list[Finding]:
    return sorted(_SqlScanner(text, dialect).run(), key=lambda f: (f.line, f.column, f.operation))


# ---------------------------------------------------------------------------
# PowerShell, Bash and Python (pattern based)
# ---------------------------------------------------------------------------


def _blank(chars, start, end):
    for k in range(start, min(end, len(chars))):
        if chars[k] not in "\r\n":
            chars[k] = " "


def split_powershell(text: str):
    """Return (code_text, strings). Comments and string contents are blanked in code_text."""
    chars = list(text)
    strings = []
    i, n = 0, len(text)
    index = LineIndex(text)
    while i < n:
        ch = text[i]
        if ch == "<" and text[i + 1 : i + 2] == "#":
            end = text.find("#>", i + 2)
            if end == -1:
                raise ScanError("unterminated block comment", index.locate(i)[0])
            _blank(chars, i, end + 2)
            i = end + 2
        elif ch == "#" and (i == 0 or text[i - 1] in " \t\r\n;(){}|,&"):
            end = text.find("\n", i)
            end = n if end == -1 else end
            _blank(chars, i, end)
            i = end
        elif ch == "@" and text[i + 1 : i + 2] in {"'", '"'} and re.match(r"[ \t]*\r?\n", text[i + 2 :]):
            quote = text[i + 1]
            match = re.compile(r"\r?\n" + quote + "@").search(text, i + 2)
            if not match:
                raise ScanError("unterminated here-string", index.locate(i)[0])
            strings.append((i, text[i + 2 : match.start()], quote == '"'))
            _blank(chars, i, match.end())
            i = match.end()
        elif ch in {"'", '"'}:
            j = i + 1
            while True:
                if j >= n:
                    raise ScanError("unterminated string", index.locate(i)[0])
                if text[j] == "`" and ch == '"':
                    j += 2
                    continue
                if text[j] == ch:
                    if text[j + 1 : j + 2] == ch:
                        j += 2
                        continue
                    break
                j += 1
            strings.append((i, text[i + 1 : j], ch == '"'))
            _blank(chars, i, j + 1)
            i = j + 1
        else:
            i += 1
    return "".join(chars), strings


_PS_BENIGN = {
    "set-location",
    "set-strictmode",
    "set-variable",
    "set-alias",
    "set-psdebug",
    "new-object",
    "new-variable",
    "new-timespan",
    "new-guid",
    "add-member",
    "start-sleep",
    "out-host",
    "out-string",
    "out-null",
    "out-default",
    "out-gridview",
    "update-typedata",
    "update-formatdata",
}
_PS_HANDLED_ELSEWHERE = {"invoke-expression", "add-type"}
_PS_READONLY_DBA = {
    "invoke-dbaquery",
    "invoke-dbawhoisactive",
    "invoke-dbadiagnosticquery",
    "invoke-dbacmsquery",
}
_PS_VERBS = (
    "remove|set|new|clear|stop|start|restart|restore|backup|copy|move|rename|add|enable|disable|"
    "grant|revoke|install|uninstall|update|reset|repair|register|unregister|publish|mount|"
    "dismount|initialize|resize|suspend|resume|invoke|send|export|out|save|tee"
)
_PS_CMDLET = re.compile(r"(?<![\w$.\-])(" + "(?:" + _PS_VERBS + r")-[A-Za-z][\w]*)", re.I)
_PS_FILE_WRITE = re.compile(r"^(out-file|export-\w+|set-content|add-content|save-\w+|tee-object|start-transcript)$")
_PS_NETWORK = re.compile(r"^(invoke-webrequest|invoke-restmethod|send-mailmessage|start-bitstransfer)$")
_PS_REMOTING = re.compile(r"^(invoke-command|enter-pssession|new-pssession)$")
_PS_OS = re.compile(
    r"^(start-process|stop-process|stop-computer|restart-computer|stop-service|start-service|"
    r"restart-service|set-service|set-executionpolicy|register-scheduledtask|unregister-scheduledtask)$"
)
_PS_SPECIAL = [
    ("Invoke-Expression", ("dynamic SQL",), re.compile(r"(?<![\w$.\-])invoke-expression\b", re.I)),
    ("Add-Type", ("dynamic SQL",), re.compile(r"(?<![\w$.\-])add-type\b", re.I)),
    (
        "dynamic code",
        ("dynamic SQL",),
        re.compile(r"\[scriptblock\]::create|\bfrombase64string\b|-encodedcommand\b|\[reflection\.assembly\]::load", re.I),
    ),
    (
        "network download",
        ("external access",),
        re.compile(r"\bdownload(?:string|file|data)\b|\bnet\.webclient\b|\bnet\.sockets\b", re.I),
    ),
]
_PS_ALIASES = re.compile(
    r"(?:^|[;|({&]|\n)[ \t]*(rm|del|erase|rmdir|rd|ri|cp|mv|copy|move|ren|kill|saps|spps|iex|iwr|irm|curl|wget)(?=[ \t]|$|\r|\n)",
    re.I,
)
_PS_ALIAS_CATEGORY = {
    "iex": ("dynamic SQL",),
    "iwr": ("external access",),
    "irm": ("external access",),
    "curl": ("external access",),
    "wget": ("external access",),
    "saps": ("os commands",),
    "spps": ("os commands",),
    "kill": ("os commands",),
}
_PS_DOT_SOURCE = re.compile(r"(?m)^[ \t]*\.[ \t]+[\\$\"'.\w]")


def _ps_cmdlet_categories(lower: str):
    if lower in _PS_BENIGN or lower in _PS_HANDLED_ELSEWHERE:
        return None
    if lower.startswith("invoke-"):
        if _PS_NETWORK.match(lower) or _PS_REMOTING.match(lower):
            return ("external access",)
        if lower.startswith("invoke-dba") and lower not in _PS_READONLY_DBA:
            return ("other",)
        return None
    if _PS_FILE_WRITE.match(lower) or _PS_NETWORK.match(lower) or _PS_REMOTING.match(lower):
        return ("external access",)
    if _PS_OS.match(lower):
        return ("os commands",)
    return ("other",)


def _ps_code_findings(code, locate):
    findings = []
    for match in _PS_CMDLET.finditer(code):
        name = match.group(1)
        cats = _ps_cmdlet_categories(name.lower())
        if cats:
            findings.append(Finding(name, cats, *locate(match.start(1))))
    for label, cats, pattern in _PS_SPECIAL:
        for match in pattern.finditer(code):
            findings.append(Finding(label, cats, *locate(match.start())))
    for match in _PS_ALIASES.finditer(code):
        alias = match.group(1).lower()
        findings.append(
            Finding(
                alias,
                _PS_ALIAS_CATEGORY.get(alias, ("other",)),
                *locate(match.start(1)),
                "alias for a command that changes state or runs code",
            )
        )
    for match in _PS_DOT_SOURCE.finditer(code):
        findings.append(
            Finding("dot-sourced script", ("external access",), *locate(match.end() - 1), "the other file is not scanned")
        )
    return findings


def scan_powershell(text: str) -> list[Finding]:
    code, strings = split_powershell(text)
    index = LineIndex(text)
    findings = _ps_code_findings(code, index.locate)
    for start, content, expandable in strings:
        ln, col = index.locate(start)
        for op, cats, offset in scan_string_statements(content):
            findings.append(
                Finding(op, cats, ln + content.count("\n", 0, offset), col, "inside a string, so it may be dynamic SQL", True)
            )
        if expandable:
            for sub in re.finditer(r"\$\(([^()]*)\)", content):
                for found in _ps_code_findings(sub.group(1), lambda _pos, ln=ln, col=col: (ln, col)):
                    findings.append(
                        Finding(found.operation, found.categories, found.line, found.column, "inside a string expression", True)
                    )
    return sorted(set(findings), key=lambda f: (f.line, f.column, f.operation))


_SH_START = r"(?:^|[;&|(]|\n)[ \t]*"
_SH_COMMANDS = [
    ("rm, rmdir or shred", ("other",), re.compile(_SH_START + r"(?:sudo[ \t]+)?(?:rm|rmdir|shred)\b")),
    ("mv, cp, dd, mkfs, chmod or chown", ("other",), re.compile(_SH_START + r"(?:sudo[ \t]+)?(?:mv|cp|dd|mkfs\S*|chmod|chown|truncate)\b")),
    ("sudo, kill or systemctl", ("os commands",), re.compile(_SH_START + r"(?:sudo|kill|pkill|killall|systemctl|service)\b")),
    ("curl, wget, ssh or scp", ("external access",), re.compile(_SH_START + r"(?:curl|wget|ssh|scp|rsync|nc|ncat)\b")),
    (
        "eval, source or sh -c",
        ("dynamic SQL",),
        re.compile(_SH_START + r"(?:eval|source)\b|\b(?:ba)?sh[ \t]+-c\b|\|[ \t]*(?:ba)?sh\b"),
    ),
    ("pg_restore or pg_ctl", ("maintenance",), re.compile(_SH_START + r"(?:pg_restore|pg_ctl|pg_resetwal)\b")),
]
_PY_COMMANDS = [
    ("os.system or subprocess", ("os commands",), re.compile(r"\bos\.(?:system|popen|exec\w*|spawn\w*)\(|\bsubprocess\.")),
    ("file changes", ("other",), re.compile(r"\bos\.(?:remove|unlink|rename|rmdir|removedirs)\(|\bshutil\.(?:rmtree|move|copy\w*)\(")),
    ("file write", ("external access",), re.compile(r"\bopen\([^)]*[\"'][wax]\+?b?[\"']")),
    ("eval or exec", ("dynamic SQL",), re.compile(r"(?<![\w.])(?:eval|exec|compile|__import__)\(|\bpickle\.loads?\(")),
    ("network access", ("external access",), re.compile(r"\b(?:requests|urllib|httpx|http\.client|socket|smtplib|ftplib|paramiko)\b")),
]


def _strip_hash_comments(text: str) -> str:
    """Blank out # comments, respecting simple quoting, and keep every offset."""
    out = []
    quote = None
    i, n = 0, len(text)
    while i < n:
        ch = text[i]
        if quote:
            out.append(ch)
            if ch == "\\" and quote == '"' and i + 1 < n:
                out.append(text[i + 1])
                i += 2
                continue
            if ch == quote:
                quote = None
            i += 1
            continue
        if ch in {"'", '"'}:
            quote = ch
            out.append(ch)
        elif ch == "#" and (i == 0 or text[i - 1] in " \t\n;|&("):
            end = text.find("\n", i)
            end = n if end == -1 else end
            out.append(" " * (end - i))
            i = end
            continue
        else:
            out.append(ch)
        i += 1
    return "".join(out)


def scan_generic(text: str, language: str) -> list[Finding]:
    code = _strip_hash_comments(text)
    index = LineIndex(code)
    findings = []
    for op, cats, offset in scan_string_statements(code, loose=True):
        ln, col = index.locate(offset)
        findings.append(Finding(op, cats, ln, col, "SQL text inside the script", True))
    for label, cats, pattern in _SH_COMMANDS if language == "bash" else _PY_COMMANDS:
        for match in pattern.finditer(code):
            start = match.start()
            while start < match.end() and code[start] in " \t\n;&|(":
                start += 1
            ln, col = index.locate(start)
            findings.append(Finding(label, cats, ln, col))
    return sorted(set(findings), key=lambda f: (f.line, f.column, f.operation))


def scan_text(text: str, language: str) -> list[Finding]:
    """Scan script text. `language` is one of tsql, pgsql, powershell, bash, python."""
    if language in LANGUAGE_DIALECT:
        return scan_sql(text, LANGUAGE_DIALECT[language])
    if language == "powershell":
        return scan_powershell(text)
    if language in {"bash", "python"}:
        return scan_generic(text, language)
    raise ValueError("unknown language " + language)


SCAN_LIMITS = {
    "tsql": "Keywords are read from code only. Comments, strings and quoted names are ignored, apart from SQL statements written inside strings.",
    "pgsql": "Keywords are read from code only, including dollar-quoted bodies. Comments, strings and quoted names are ignored, apart from SQL statements written inside strings.",
    "powershell": "PowerShell is not parsed. Commands and embedded SQL are matched by pattern, so code built at run time or kept in other files cannot be seen.",
    "bash": "Bash is not parsed. Commands and SQL text are matched by pattern, so code built at run time or kept in other files cannot be seen.",
    "python": "Python is not parsed. Calls and SQL text are matched by pattern, so code built at run time or kept in other files cannot be seen.",
}
