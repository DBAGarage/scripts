"""Shared helpers for the checker tests."""

import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FIXTURES = os.path.join(HERE, "fixtures")
sys.path.insert(0, os.path.join(ROOT, "tools"))


def fixture_text(*parts):
    with open(os.path.join(FIXTURES, *parts), encoding="utf-8") as handle:
        return handle.read()


class RepoCase(unittest.TestCase):
    """A test case that builds a small throwaway repository in a temp folder."""

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="dbagarage-test-")
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)

    def write(self, rel, content, mode="w"):
        full = os.path.join(self.root, *rel.split("/"))
        os.makedirs(os.path.dirname(full), exist_ok=True)
        if isinstance(content, bytes):
            mode = "wb"
        kwargs = {} if mode == "wb" else {"encoding": "utf-8", "newline": ""}
        with open(full, mode, **kwargs) as handle:
            handle.write(content)
        return rel

    def check(self, rel):
        import check_scripts

        return check_scripts.check_file(self.root, rel)

    def codes(self, rel, severity=None):
        result = self.check(rel)
        return [i.code for i in result.issues if severity is None or i.severity == severity]


def with_header(**overrides):
    """A complete, valid T-SQL header. Pass field overrides by key, for example safety_label='Makes changes'."""
    fields = {
        "Script name": "Blocked sessions",
        "Author": "Test Author",
        "Contact": "@testauthor",
        "Description": "Lists sessions that are waiting on another session.",
        "Language": "T-SQL",
        "Supported versions": "SQL Server 2016 and later",
        "Tested on": "SQL Server 2022",
        "Safety label": "Read-only",
        "Changes made": "None",
        "Required permissions": "VIEW SERVER STATE",
        "Dependencies": "None",
        "Usage": "Run it in any database.",
        "Expected output": "One row per blocked session.",
        "Risks": "Low. It only reads a view.",
        "Original source": "None",
        "Original license": "Not applicable",
        "Last updated date": "2026-06-01",
    }
    for key, value in overrides.items():
        fields[key.replace("_", " ").capitalize()] = value
    lines = [f"{label}: {value}" for label, value in fields.items() if value is not None]
    return "/*\n" + "\n".join(lines) + "\n*/\n"
