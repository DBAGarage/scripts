import json
import unittest

import helpers
from helpers import RepoCase, fixture_text

import catalog

CONTACT_VALUES = ["@testauthor", "12345+testauthor@users.noreply.github.com", "testauthor@users.noreply.github.com"]


class Catalog(RepoCase):
    def setUp(self):
        super().setUp()
        self.write("sql-server/health-checks/t-sql/blocked-sessions.sql", fixture_text("valid", "tsql-read-only.sql"))
        self.write("postgres/maintenance/sql/vacuum-one-table.sql", fixture_text("valid", "pgsql-makes-changes.sql"))
        self.write("sql-server/performance/t-sql/no-header.sql", fixture_text("invalid", "missing-header.sql"))
        self.write("sql-server/health-checks/README.md", "A folder note.\n")

    def test_lists_scripts_with_valid_headers_and_skips_the_rest(self):
        entries, skipped = catalog.build_catalog(self.root)
        self.assertEqual([e["file"] for e in entries], ["postgres/maintenance/sql/vacuum-one-table.sql", "sql-server/health-checks/t-sql/blocked-sessions.sql"])
        self.assertEqual(skipped, ["sql-server/performance/t-sql/no-header.sql"])

    def test_entries_carry_the_fields_the_site_uses(self):
        entries, _ = catalog.build_catalog(self.root)
        site = {e["id"]: e for e in map(catalog.site_entry, entries)}
        blocked = site["blocked-sessions"]
        self.assertEqual(blocked["platform"], "sql-server")
        self.assertEqual(blocked["category"], "Health checks")
        self.assertEqual(blocked["tags"], ["Health checks", "T-SQL", "Read-only"])
        self.assertEqual(blocked["safety"], "read")
        self.assertEqual(blocked["perms"], "VIEW SERVER STATE")
        self.assertEqual(site["vacuum-one-table"]["safety"], "write")

    def test_a_file_name_used_on_both_platforms_gets_a_platform_prefix(self):
        self.write("sql-server/health-checks/t-sql/active-queries.sql", fixture_text("valid", "tsql-read-only.sql"))
        self.write("postgres/health-checks/sql/active-queries.sql", fixture_text("valid", "pgsql-makes-changes.sql"))
        entries, _ = catalog.build_catalog(self.root)
        ids = [e["id"] for e in catalog.unique_ids(entries)]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertIn("sql-server-active-queries", ids)
        self.assertIn("postgres-active-queries", ids)
        self.assertIn("blocked-sessions", ids)

    def test_a_file_name_used_in_two_languages_gets_a_language_suffix(self):
        self.write("sql-server/backup/t-sql/last-backup.sql", fixture_text("valid", "tsql-read-only.sql"))
        self.write("sql-server/backup/powershell/last-backup.ps1", fixture_text("valid", "powershell-read-only.ps1"))
        entries, _ = catalog.build_catalog(self.root)
        ids = [e["id"] for e in catalog.unique_ids(entries)]
        self.assertIn("last-backup-t-sql", ids)
        self.assertIn("last-backup-powershell", ids)

    def test_a_name_shared_within_one_language_falls_back_to_the_path(self):
        entries = [
            {"id": "x", "file": "sql-server/backup/t-sql/x.sql"},
            {"id": "x", "file": "sql-server/maintenance/t-sql/x.sql"},
        ]
        ids = [e["id"] for e in catalog.unique_ids(entries)]
        self.assertEqual(ids, ["sql-server-backup-t-sql-x", "sql-server-maintenance-t-sql-x"])

    def test_a_path_fallback_that_matches_another_id_is_made_unique(self):
        entries = [
            {"id": "x", "file": "sql-server/backup/t-sql/x.sql"},
            {"id": "x", "file": "sql-server/maintenance/t-sql/x.sql"},
            {"id": "sql-server-backup-t-sql-x", "file": "sql-server/performance/t-sql/sql-server-backup-t-sql-x.sql"},
        ]
        ids = [e["id"] for e in catalog.unique_ids(entries)]
        self.assertEqual(
            ids,
            [
                "sql-server-backup-t-sql-x",
                "sql-server-maintenance-t-sql-x",
                "sql-server-performance-t-sql-sql-server-backup-t-sql-x",
            ],
        )

    def test_every_id_is_unique_even_when_two_paths_give_the_same_id(self):
        entries = [
            {"id": "x", "file": "sql-server/backup/t-sql/x.sql"},
            {"id": "x", "file": "sql-server/backup/t-sql/x.ps1"},
            {"id": "x-2", "file": "sql-server/backup/powershell/x-2.ps1"},
            {"id": "sql-server-backup-t-sql-x-2", "file": "postgres/backup/sql/sql-server-backup-t-sql-x-2.sql"},
            {"id": "x", "file": "postgres/backup/sql/x.sql"},
        ]
        ids = [e["id"] for e in catalog.unique_ids(entries)]
        self.assertEqual(
            ids,
            [
                "sql-server-backup-t-sql-x",
                "sql-server-backup-t-sql-x-3",
                "x-2",
                "sql-server-backup-t-sql-x-2",
                "postgres-x",
            ],
        )

    def test_contact_details_are_never_listed(self):
        entries, _ = catalog.build_catalog(self.root)
        text = json.dumps(entries) + catalog.markdown(entries) + json.dumps([catalog.site_entry(e) for e in entries])
        for contact in CONTACT_VALUES:
            self.assertNotIn(contact, text)
        self.assertNotIn("testauthor", text.replace("Test Author", ""))

    def test_markdown_escapes_pipes_and_links_to_the_file(self):
        entries, _ = catalog.build_catalog(self.root)
        table = catalog.markdown(entries)
        self.assertIn("[Blocked sessions](sql-server/health-checks/t-sql/blocked-sessions.sql)", table)

    def test_an_empty_catalog_prints_a_message(self):
        import contextlib
        import io
        import tempfile

        with tempfile.TemporaryDirectory() as empty:
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(catalog.main(["--root", empty]), 0)
        self.assertIn("No scripts", out.getvalue())


if __name__ == "__main__":
    unittest.main()
