import unittest

import helpers
import script_header


def problems(text, ext=".sql", platform="sql-server"):
    body, first = script_header.extract_header(text, ext)
    header, duplicates = script_header.parse_fields(body, first)
    return duplicates + script_header.validate_header(header, platform, ext)


def codes(text, **kwargs):
    return [p.code for p in problems(text, **kwargs)]


class HeaderShape(unittest.TestCase):
    def test_a_complete_header_passes(self):
        self.assertEqual(problems(helpers.with_header()), [])

    def test_every_required_field_is_needed(self):
        for _, key in script_header.FIELDS:
            if key == "original_license":
                continue
            label = script_header.KEY_TO_LABEL[key].capitalize().replace(" ", "_")
            with self.subTest(field=key):
                self.assertIn("header-missing-field", codes(helpers.with_header(**{label: None})))

    def test_no_header_is_reported_by_extract(self):
        self.assertIsNone(script_header.extract_header("SELECT 1;", ".sql"))
        self.assertIsNone(script_header.extract_header("/* not closed", ".sql"))
        self.assertIsNone(script_header.extract_header("Get-Date", ".ps1"))

    def test_duplicate_fields_are_reported(self):
        text = helpers.with_header().replace("*/", "Author: Someone Else\n*/")
        self.assertIn("header-duplicate", codes(text))

    def test_multiline_values_are_joined(self):
        text = helpers.with_header(Description="Lists sessions\n  that are waiting on another session.")
        self.assertEqual(problems(text), [])

    def test_hash_comment_headers_work_for_bash_and_python(self):
        lines = helpers.with_header(Language="Bash").strip().split("\n")[1:-1]
        text = "#!/usr/bin/env bash\n" + "\n".join("# " + line for line in lines) + "\nset -eu\n"
        body, first = script_header.extract_header(text, ".sh")
        header, _ = script_header.parse_fields(body, first)
        self.assertEqual(header.values["script_name"], "Blocked sessions")
        self.assertEqual(script_header.validate_header(header, "sql-server", ".sh"), [])

    def test_powershell_header_may_follow_requires(self):
        lines = helpers.with_header(Language="PowerShell").strip().split("\n")[1:-1]
        text = "#Requires -Version 5.1\n<#\n" + "\n".join(lines) + "\n#>\n"
        self.assertIsNotNone(script_header.extract_header(text, ".ps1"))


class HeaderRules(unittest.TestCase):
    def test_placeholders_are_rejected(self):
        for value in ["<your name>", "TODO", "TBD", "YYYY-MM-DD"]:
            with self.subTest(value=value):
                self.assertIn("header-placeholder", codes(helpers.with_header(Author=value)))

    def test_empty_values_are_rejected(self):
        self.assertIn("header-empty-field", codes(helpers.with_header(Risks="")))

    def test_safety_label_must_be_one_of_two_values(self):
        self.assertIn("header-safety-label", codes(helpers.with_header(Safety_label="Safe")))
        self.assertEqual(problems(helpers.with_header(Safety_label="read-only")), [])

    def test_changes_made_must_match_the_label(self):
        self.assertIn("header-changes-mismatch", codes(helpers.with_header(Safety_label="Read-only", Changes_made="update")))
        self.assertIn("header-changes-mismatch", codes(helpers.with_header(Safety_label="Makes changes", Changes_made="None")))
        self.assertEqual(problems(helpers.with_header(Safety_label="Makes changes", Changes_made="update, delete, dynamic SQL")), [])

    def test_changes_made_rejects_unknown_terms(self):
        self.assertIn("header-changes-made", codes(helpers.with_header(Safety_label="Makes changes", Changes_made="everything")))

    def test_contact_accepts_email_noreply_and_handle(self):
        for contact in ["someone@mycompany.io", "12345+someone@users.noreply.github.com", "@someone"]:
            with self.subTest(contact=contact):
                self.assertEqual(problems(helpers.with_header(Contact=contact)), [])

    def test_example_addresses_count_as_placeholders(self):
        self.assertIn("header-placeholder", codes(helpers.with_header(Contact="someone@example.com")))

    def test_contact_must_be_reachable(self):
        self.assertIn("header-contact", codes(helpers.with_header(Contact="call me")))

    def test_dates_must_be_real_and_not_in_the_future(self):
        self.assertIn("header-date", codes(helpers.with_header(Last_updated_date="June 1")))
        self.assertIn("header-date", codes(helpers.with_header(Last_updated_date="2999-01-01")))

    def test_versions_must_name_the_platform_and_a_version(self):
        self.assertIn("header-versions", codes(helpers.with_header(Supported_versions="PostgreSQL 14 and later")))
        self.assertIn("header-versions", codes(helpers.with_header(Supported_versions="SQL Server")))
        self.assertIn("header-tested", codes(helpers.with_header(Tested_on="works fine")))

    def test_not_tested_is_allowed_when_it_is_said_plainly(self):
        self.assertEqual(problems(helpers.with_header(Tested_on="Not tested, no test instance available")), [])

    def test_language_must_be_known_and_match_the_file(self):
        self.assertIn("header-language", codes(helpers.with_header(Language="Perl")))
        self.assertIn("header-language-mismatch", codes(helpers.with_header(Language="PowerShell")))

    def test_adapted_scripts_need_a_compatible_license(self):
        adapted = helpers.with_header(Original_source="https://example.org/some-script", Original_license=None)
        self.assertIn("header-license-missing", codes(adapted))
        for lic in ["GPL-3.0", "All rights reserved", "Non-commercial use only", "Internal use only"]:
            with self.subTest(license=lic):
                text = helpers.with_header(Original_source="https://example.org/some-script", Original_license=lic)
                self.assertIn("header-license-incompatible", codes(text))
        ok = helpers.with_header(Original_source="https://example.org/some-script", Original_license="MIT")
        self.assertEqual(problems(ok), [])


class ChangesParsing(unittest.TestCase):
    def test_none_and_lists(self):
        self.assertEqual(script_header.parse_changes("None"), ([], []))
        self.assertEqual(script_header.parse_changes("update, delete"), (["update", "delete"], []))
        self.assertEqual(script_header.parse_changes("update and dynamic SQL"), (["update", "dynamic SQL"], []))
        self.assertEqual(script_header.parse_changes("other (stops a job)"), (["other"], []))


if __name__ == "__main__":
    unittest.main()
