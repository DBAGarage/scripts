import contextlib
import io
import json
import os
import subprocess
import unittest

import helpers
from helpers import RepoCase, fixture_text, with_header

import check_scripts

WORD = "pass" + "word"
FAKE_VALUE = "Zq7" + "Lm2Xp9" + "Rt4"
PRIVATE_KEY = "-----BEGIN " + "RSA PRIVATE KEY-----"

SAMPLES = {
    "valid/tsql-read-only.sql": "sqlserver/monitoring/blocked-sessions.sql",
    "valid/tsql-makes-changes.sql": "sqlserver/maintenance/update-statistics-preview.sql",
    "valid/pgsql-read-only.sql": "postgres/monitoring/active-queries.sql",
    "valid/pgsql-makes-changes.sql": "postgres/maintenance/vacuum-one-table.sql",
    "valid/powershell-read-only.ps1": "sqlserver/backup/last-backup.ps1",
    "valid/powershell-makes-changes.ps1": "sqlserver/maintenance/stop-agent-job.ps1",
}


def run_cli(root, *args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = check_scripts.main(["--root", root, *args])
    return code, out.getvalue()


class ValidScripts(RepoCase):
    def test_every_valid_fixture_passes(self):
        for fixture, rel in SAMPLES.items():
            with self.subTest(fixture=fixture):
                self.write(rel, fixture_text(*fixture.split("/")))
                result = self.check(rel)
                self.assertEqual([i for i in result.issues if i.severity == "error"], [], rel)

    def test_read_only_scripts_are_not_flagged_and_makes_changes_scripts_are(self):
        for fixture, rel in SAMPLES.items():
            with self.subTest(fixture=fixture):
                self.write(rel, fixture_text(*fixture.split("/")))
                self.assertEqual(self.check(rel).flagged, "makes-changes" in fixture, rel)

    def test_crlf_line_endings_and_a_utf8_bom_are_fine(self):
        text = fixture_text("valid", "tsql-read-only.sql").replace("\n", "\r\n")
        self.write("sqlserver/monitoring/blocked-sessions.sql", ("\ufeff" + text).encode("utf-8"))
        self.assertEqual(self.codes("sqlserver/monitoring/blocked-sessions.sql", "error"), [])

    def test_contact_emails_are_not_treated_as_secrets(self):
        for contact in ["someone@mycompany.io", "12345+someone@users.noreply.github.com", "@someone"]:
            with self.subTest(contact=contact):
                self.write("sqlserver/monitoring/blocked-sessions.sql", with_header(Contact=contact) + "SELECT 1;\n")
                self.assertEqual(self.codes("sqlserver/monitoring/blocked-sessions.sql"), [])


class HeadersAndLabels(RepoCase):
    path = "sqlserver/monitoring/blocked-sessions.sql"

    def test_missing_header_fails_and_is_flagged(self):
        self.write(self.path, fixture_text("invalid", "missing-header.sql"))
        self.assertIn("header-missing", self.codes(self.path, "error"))
        self.assertTrue(self.check(self.path).flagged)

    def test_an_incomplete_header_fails(self):
        self.write(self.path, with_header(Risks=None) + "SELECT 1;\n")
        self.assertIn("header-missing-field", self.codes(self.path, "error"))

    def test_a_read_only_label_cannot_hide_a_change(self):
        for statement in ["DELETE FROM dbo.t WHERE id = 1;", "UPDATE dbo.t SET id = 1;", "DROP TABLE dbo.t;", "TRUNCATE TABLE dbo.t;"]:
            with self.subTest(statement=statement):
                self.write(self.path, with_header() + statement + "\n")
                self.assertIn("label-mismatch", self.codes(self.path, "error"))

    def test_a_makes_changes_script_must_declare_what_it_changes(self):
        body = with_header(Safety_label="Makes changes", Changes_made="update") + "DELETE FROM dbo.t WHERE id = 1;\n"
        self.write(self.path, body)
        self.assertIn("changes-not-declared", self.codes(self.path, "error"))
        body = with_header(Safety_label="Makes changes", Changes_made="update, delete") + "DELETE FROM dbo.t WHERE id = 1;\n"
        self.write(self.path, body)
        self.assertEqual(self.codes(self.path, "error"), [])

    def test_risky_words_in_comments_and_strings_do_not_trip_a_read_only_script(self):
        body = with_header() + "-- DELETE and DROP are only words here\nSELECT 'Update complete' AS note;\n"
        self.write(self.path, body)
        result = self.check(self.path)
        self.assertEqual([i.code for i in result.issues], [])
        self.assertFalse(result.flagged)

    def test_statements_hidden_in_a_string_are_flagged_for_review(self):
        body = with_header() + "DECLARE @s nvarchar(max) = N'DELETE FROM dbo.t';\nSELECT 1;\n"
        self.write(self.path, body)
        self.assertTrue(self.check(self.path).flagged)

    def test_a_script_that_cannot_be_scanned_fails(self):
        self.write(self.path, with_header() + "SELECT 1; /* never closed\n")
        self.assertIn("scan-failed", self.codes(self.path, "error"))
        self.assertTrue(self.check(self.path).flagged)

    def test_postgres_scripts_use_the_postgres_scanner(self):
        path = "postgres/monitoring/drop-things.sql"
        header = with_header(Language="PostgreSQL SQL", Supported_versions="PostgreSQL 12 and later", Tested_on="PostgreSQL 16")
        self.write(path, header + "DO $$ BEGIN DROP TABLE t; END $$;\n")
        self.assertIn("label-mismatch", self.codes(path, "error"))

    def test_powershell_scripts_are_pattern_checked_only(self):
        path = "sqlserver/maintenance/clean-up.ps1"
        header = with_header(Language="PowerShell").replace("/*", "<#").replace("*/", "#>")
        self.write(path, header + "Invoke-Sqlcmd -Query 'DELETE FROM dbo.t'\n")
        self.assertIn("label-mismatch", self.codes(path, "error"))


class LocationAndNames(RepoCase):
    def ok(self, rel):
        self.write(rel, with_header() + "SELECT 1;\n")
        return self.codes(rel, "error")

    def test_good_names_pass(self):
        self.assertEqual(self.ok("sqlserver/performance/blocking-sessions.sql"), [])
        self.assertEqual(self.ok("sqlserver/security/orphaned-users2.sql"), [])

    def test_bad_names_fail(self):
        for rel in [
            "sqlserver/performance/Blocking Sessions.sql",
            "sqlserver/performance/blocking_sessions.sql",
            "sqlserver/performance/BlockingSessions.sql",
            "sqlserver/performance/" + "a" * 70 + ".sql",
            "sqlserver/performance/-leading-hyphen.sql",
            "sqlserver/performance/double--hyphen.sql",
        ]:
            with self.subTest(rel=rel):
                self.assertIn("script-name", self.ok(rel))

    def test_wrong_folders_fail(self):
        for rel in [
            "script.sql",
            "sqlserver/script.sql",
            "sqlserver/unknown-area/script.sql",
            "sqlserver/performance/nested/script.sql",
            "docs/script.sql",
            "mysql/performance/script.sql",
        ]:
            with self.subTest(rel=rel):
                self.assertTrue({"script-location"} & set(self.ok(rel)), rel)


class FolderNameHints(RepoCase):
    def message(self, rel):
        self.write(rel, with_header() + "SELECT 1;\n")
        return " ".join(i.message for i in self.check(rel).issues if i.code == "script-location")

    def test_other_spellings_of_the_platform_say_what_to_use(self):
        for rel, wanted in [
            ("sql-server/monitoring/active-queries.sql", "sqlserver"),
            ("sql_server/monitoring/active-queries.sql", "sqlserver"),
            ("SQLServer/monitoring/active-queries.sql", "sqlserver"),
            ("MSSQL/monitoring/active-queries.sql", "sqlserver"),
            ("PostgreSQL/monitoring/active-queries.sql", "postgres"),
            ("postgresql/monitoring/active-queries.sql", "postgres"),
            ("Postgres/monitoring/active-queries.sql", "postgres"),
        ]:
            with self.subTest(rel=rel):
                self.assertIn(f"should be named {wanted}", self.message(rel))

    def test_a_capitalized_category_folder_says_to_use_lowercase(self):
        self.assertIn("should be named monitoring", self.message("postgres/Monitoring/active-queries.sql"))

    def test_unrelated_folders_get_no_hint(self):
        self.assertNotIn("should be named", self.message("docs/active-queries.sql"))
        self.assertNotIn("should be named", self.message("sqlserver/unknown-area/active-queries.sql"))


class UnreadableAndForbiddenFiles(RepoCase):
    path = "sqlserver/monitoring/blocked-sessions.sql"

    def test_utf16_files_fail_with_a_clear_reason(self):
        self.write(self.path, with_header().encode("utf-16"))
        result = self.check(self.path)
        self.assertEqual([i.code for i in result.issues], ["unreadable-file"])
        self.assertIn("UTF-16", result.issues[0].message)
        self.assertTrue(result.flagged)

    def test_utf16_without_a_bom_fails_too(self):
        self.write(self.path, with_header().encode("utf-16-le"))
        self.assertIn("unreadable-file", self.codes(self.path, "error"))

    def test_invalid_utf8_fails(self):
        self.write(self.path, with_header().encode("utf-8") + b"SELECT '\xe9';\n")
        self.assertIn("unreadable-file", self.codes(self.path, "error"))

    def test_binary_content_fails(self):
        self.write(self.path, b"SELECT 1;\x00\x01\x02")
        self.assertIn("unreadable-file", self.codes(self.path, "error"))

    def test_very_large_files_fail(self):
        self.write(self.path, with_header() + "-- " + "x" * (check_scripts.MAX_FILE_BYTES + 10))
        self.assertIn("unreadable-file", self.codes(self.path, "error"))

    @unittest.skipIf(os.name == "nt", "symbolic links need extra rights on Windows")
    def test_symbolic_links_fail(self):
        self.write("target.txt", "hello")
        link = os.path.join(self.root, "sqlserver", "monitoring")
        os.makedirs(link)
        os.symlink(os.path.join(self.root, "target.txt"), os.path.join(link, "link.sql"))
        self.assertIn("symlink", self.codes("sqlserver/monitoring/link.sql", "error"))

    def test_forbidden_file_types_fail_anywhere(self):
        for rel in [
            "sqlserver/backup/prod.bak",
            "postgres/backup/prod.dump",
            ".env",
            "docs/.env.local",
            "sqlserver/security/server.pem",
            "export.csv",
            ".pgpass",
            "pg_service.conf",
            "sqlserver/security/connectionstrings.json",
        ]:
            with self.subTest(rel=rel):
                self.write(rel, "nothing secret in here\n")
                self.assertEqual(self.codes(rel, "error"), ["forbidden-file"])


class SecretsInFiles(RepoCase):
    def test_secrets_in_scripts_and_docs_fail_without_showing_the_value(self):
        cases = {
            "sqlserver/security/create-login.sql": with_header() + f"CREATE LOGIN app WITH {WORD} = '{FAKE_VALUE}';\n",
            "docs/notes.md": f"Server=myserver;Database=mydb;{WORD}={FAKE_VALUE};\n",
            "tools/helper.py": PRIVATE_KEY + "\n",
        }
        for rel, text in cases.items():
            with self.subTest(rel=rel):
                self.write(rel, text)
                result = self.check(rel)
                errors = [i for i in result.issues if i.severity == "error"]
                self.assertTrue(errors, rel)
                for issue in result.issues:
                    self.assertNotIn(FAKE_VALUE, issue.message)

    def test_fixtures_are_still_scanned_for_secrets(self):
        self.write("tests/fixtures/valid/leaky.sql", f"-- {WORD} = '{FAKE_VALUE}'\n")
        self.assertTrue(self.codes("tests/fixtures/valid/leaky.sql", "error"))

    def test_placeholders_in_templates_and_docs_are_fine(self):
        self.write("docs/example.md", f"Use Server=myserver;{WORD}=<{WORD}>; and keep the real value out of the file.\n")
        self.assertEqual(self.codes("docs/example.md"), [])

    def test_templates_may_have_placeholders_but_must_still_have_every_field(self):
        body = with_header(Author="<your name>", Contact="<your email address>", Last_updated_date="<YYYY-MM-DD>")
        self.write("templates/tsql-script.sql", body + "SELECT 1;\n")
        self.assertEqual(self.codes("templates/tsql-script.sql", "error"), [])
        self.write("templates/tsql-script.sql", with_header(Risks=None) + "SELECT 1;\n")
        self.assertIn("header-missing-field", self.codes("templates/tsql-script.sql", "error"))


class CommandLine(RepoCase):
    def setUp(self):
        super().setUp()
        self.write("sqlserver/monitoring/blocked-sessions.sql", fixture_text("valid", "tsql-read-only.sql"))
        self.write("sqlserver/maintenance/update-statistics-preview.sql", fixture_text("valid", "tsql-makes-changes.sql"))

    def test_exit_code_is_zero_when_only_reviews_are_flagged(self):
        code, output = run_cli(self.root)
        self.assertEqual(code, 0, output)
        self.assertIn("1 files flagged", output)

    def test_exit_code_is_one_when_there_is_an_error(self):
        self.write("sqlserver/monitoring/no-header.sql", fixture_text("invalid", "missing-header.sql"))
        code, output = run_cli(self.root)
        self.assertEqual(code, 1)
        self.assertIn("no-header.sql:1:1: error [header-missing]", output)

    def test_json_output_lists_files_and_issues(self):
        self.write("sqlserver/monitoring/no-header.sql", fixture_text("invalid", "missing-header.sql"))
        code, output = run_cli(self.root, "--format", "json")
        data = json.loads(output)
        self.assertEqual(code, 1)
        self.assertTrue(data)

    def test_github_format_prints_annotations(self):
        self.write("sqlserver/monitoring/no-header.sql", fixture_text("invalid", "missing-header.sql"))
        code, output = run_cli(self.root, "--format", "github")
        self.assertIn("::error file=sqlserver/monitoring/no-header.sql", output)

    def test_checking_named_paths_only_checks_those_paths(self):
        self.write("sqlserver/monitoring/no-header.sql", fixture_text("invalid", "missing-header.sql"))
        code, _ = run_cli(self.root, os.path.join(self.root, "sqlserver", "monitoring", "blocked-sessions.sql"))
        self.assertEqual(code, 0)

    def test_a_missing_path_is_an_error(self):
        with self.assertRaises(SystemExit):
            run_cli(self.root, "nope.sql")

    def git(self, *args):
        subprocess.run(
            ["git", "-c", "user.name=Test", "-c", "user.email=test@users.noreply.github.com", "-c", "commit.gpgsign=false", *args],
            cwd=self.root,
            check=True,
            capture_output=True,
        )

    def test_changed_since_only_checks_what_changed(self):
        self.git("init", "-q", "-b", "main")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "base")
        self.git("checkout", "-q", "-b", "feature")
        self.write("sqlserver/monitoring/no-header.sql", fixture_text("invalid", "missing-header.sql"))
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "add a bad script")
        self.assertEqual(check_scripts.discover(self.root, [], "main"), ["sqlserver/monitoring/no-header.sql"])
        code, output = run_cli(self.root, "--changed-since", "main")
        self.assertEqual(code, 1)
        self.assertIn("Checked 1 files", output)


if __name__ == "__main__":
    unittest.main()
