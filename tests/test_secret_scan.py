import unittest

import helpers  # noqa: F401
import secret_scan

# Fake secrets are built at run time from pieces, so this file never contains a
# value that a secret scanner would report.
WORD = "pass" + "word"
FAKE_VALUE = "Zq7" + "Lm2Xp9" + "Rt4"
AWS = "AK" + "IA" + "ABCDEFGHIJKLMNOP"
GITHUB = "gh" + "p_" + "a1B2c3D4e5" * 4
SLACK = "xo" + "xb-" + "1234567890-abcdefghij"
PRIVATE_KEY = "-----BEGIN " + "RSA PRIVATE KEY-----"


def rules(text):
    return {f.rule for f in secret_scan.scan_secrets(text) if f.severity == "error"}


class ForbiddenFiles(unittest.TestCase):
    def test_credential_files_are_rejected(self):
        for name in [
            ".env",
            "config/.env.production",
            "prod.env",
            "deploy.pem",
            "server.key",
            "cert.pfx",
            ".pgpass",
            "pgpass.conf",
            "pg_service.conf",
            "id_rsa",
            "sql-server/security/connectionstrings.json",
            "appsettings.Production.json",
            "web.config",
            "terraform.tfstate",
            "prod.tfvars",
        ]:
            with self.subTest(name=name):
                self.assertIsNotNone(secret_scan.forbidden_path(name))

    def test_backups_database_files_and_exports_are_rejected(self):
        for name in ["a.bak", "a.trn", "a.mdf", "a.ldf", "a.bacpac", "a.dump", "a.sqlite", "export.csv", "report.xlsx", "plan.sqlplan", "a.zip", "capture.xel"]:
            with self.subTest(name=name):
                self.assertIsNotNone(secret_scan.forbidden_path(name))

    def test_names_are_matched_without_regard_to_case(self):
        self.assertIsNotNone(secret_scan.forbidden_path("Server.PEM"))
        self.assertIsNotNone(secret_scan.forbidden_path("PGPASS.CONF"))

    def test_ordinary_files_are_allowed(self):
        for name in ["sql-server/health-checks/blocked-sessions.sql", "README.md", "templates/tsql-script.sql", "environment.ps1", "keys.sql"]:
            with self.subTest(name=name):
                self.assertIsNone(secret_scan.forbidden_path(name))

    def test_env_variants_are_rejected(self):
        self.assertIsNotNone(secret_scan.forbidden_path(".env.local"))
        self.assertIsNotNone(secret_scan.forbidden_path(".env.md"))


class SecretPatterns(unittest.TestCase):
    def test_private_key_block(self):
        self.assertIn("private-key", rules(PRIVATE_KEY + "\nabc\n"))

    def test_known_token_formats(self):
        self.assertIn("aws-access-key", rules("key = " + AWS))
        self.assertIn("github-token", rules("token " + GITHUB))
        self.assertIn("slack-token", rules(SLACK))

    def test_password_in_sql(self):
        self.assertIn("password-literal", rules(f"CREATE LOGIN app WITH {WORD} = '{FAKE_VALUE}';"))
        self.assertIn("password-literal", rules(f"ALTER ROLE app WITH LOGIN {WORD} '{FAKE_VALUE}';"))
        self.assertIn("password-literal", rules(f"CREATE USER app IDENTIFIED BY '{FAKE_VALUE}';"))

    def test_password_in_connection_strings(self):
        self.assertIn("connection-string-password", rules(f"Server=myserver;Database=mydb;User Id=app;{WORD}={FAKE_VALUE};"))
        self.assertIn("url-password", rules(f"postgresql://app:{FAKE_VALUE}@myserver:5432/mydb"))

    def test_password_in_commands(self):
        self.assertIn("pgpassword-literal", rules(f"PGPASSWORD={FAKE_VALUE} psql -h myserver"))
        self.assertIn("sqlcmd-password", rules(f"sqlcmd -S myserver -U app -P {FAKE_VALUE} -Q \"select 1\""))
        self.assertIn("securestring-literal", rules(f"ConvertTo-SecureString '{FAKE_VALUE}' -AsPlainText -Force"))

    def test_secret_literals(self):
        self.assertIn("secret-literal", rules(f"client_secret = '{FAKE_VALUE}{FAKE_VALUE}'"))
        self.assertIn("secret-literal", rules(f"api_key = '{FAKE_VALUE}{FAKE_VALUE}'"))

    def test_placeholders_are_allowed(self):
        for text in [
            f"Server=myserver;{WORD}=<{WORD}>;",
            f"Server=myserver;{WORD}=$env:DB_PASSWORD;",
            f"$cred = Get-Credential # asks for the {WORD}",
            f"PGPASSWORD=$PGPASSWORD psql -h myserver",
            f"CREATE LOGIN app WITH {WORD} = @Password;",
            f"postgresql://app:<{WORD}>@myserver/mydb",
            f"{WORD} = 'changeme'",
            f"sqlcmd -S myserver -U app -P $env:SQLCMDPASSWORD",
        ]:
            with self.subTest(text=text):
                self.assertEqual(rules(text), set())

    def test_plain_prose_is_allowed(self):
        self.assertEqual(rules(f"-- Never put a {WORD} in a script. Use a placeholder."), set())
        self.assertEqual(rules("Tested on SQL Server 2022."), set())

    def test_contact_emails_are_not_flagged(self):
        for contact in [
            "Contact: someone@example.com",
            "Contact: 12345+someone@users.noreply.github.com",
            "Contact: someone@users.noreply.github.com",
            "Contact: @someone",
            "Author: Someone, someone@dba.example.org",
        ]:
            with self.subTest(contact=contact):
                self.assertEqual([f.rule for f in secret_scan.scan_secrets(contact)], [])

    def test_the_matched_value_is_never_in_the_message(self):
        text = f"CREATE LOGIN app WITH {WORD} = '{FAKE_VALUE}';\n" + AWS + "\n" + PRIVATE_KEY
        for finding in secret_scan.scan_secrets(text):
            for secret in (FAKE_VALUE, AWS):
                self.assertNotIn(secret, finding.message)
                self.assertNotIn(secret, repr(finding))

    def test_line_and_column_are_reported(self):
        findings = secret_scan.scan_secrets("SELECT 1;\nSELECT 2; -- " + PRIVATE_KEY)
        self.assertEqual([(f.rule, f.line) for f in findings], [("private-key", 2)])

    def test_internal_addresses_are_only_warnings(self):
        findings = secret_scan.scan_secrets("Server=10.20.30.40;")
        self.assertEqual({f.severity for f in findings}, {"warning"})


if __name__ == "__main__":
    unittest.main()
