import unittest

import helpers  # noqa: F401  (sets up the import path)
import risk_scan


def scan(language, text):
    return risk_scan.scan_text(text, language)


def categories(language, text):
    return {c for f in scan(language, text) for c in f.categories}


def operations(language, text):
    return {f.operation for f in scan(language, text)}


class SafeScripts(unittest.TestCase):
    def test_plain_selects_are_clean(self):
        self.assertEqual(scan("tsql", "SELECT name FROM sys.databases WHERE database_id > 4;"), [])
        self.assertEqual(scan("pgsql", "SELECT pid FROM pg_stat_activity WHERE state <> 'idle';"), [])

    def test_words_in_comments_are_ignored(self):
        self.assertEqual(scan("tsql", "-- DELETE FROM t\n/* DROP TABLE t; /* nested UPDATE */ TRUNCATE TABLE t */\nSELECT 1;"), [])
        self.assertEqual(scan("pgsql", "-- DROP TABLE t\nSELECT 1;"), [])

    def test_prose_in_strings_and_names_is_ignored(self):
        self.assertEqual(scan("tsql", "SELECT 'Update complete' AS note, 1 AS [delete], 2 AS \"drop\";"), [])
        self.assertEqual(scan("pgsql", 'SELECT \'Nothing to delete here\' AS note, 1 AS "drop";'), [])

    def test_clauses_that_only_look_like_changes_are_ignored(self):
        self.assertEqual(scan("pgsql", "SELECT * FROM t WHERE id = 1 FOR UPDATE;"), [])
        self.assertEqual(scan("tsql", "SELECT * FROM a INNER MERGE JOIN b ON a.id = b.id;"), [])
        self.assertEqual(scan("pgsql", "EXPLAIN ANALYZE SELECT 1;"), [])

    def test_temp_tables_are_scratch_space(self):
        self.assertEqual(scan("tsql", "CREATE TABLE #work (id int); INSERT INTO #work VALUES (1); DELETE FROM #work;"), [])
        self.assertEqual(scan("tsql", "DECLARE @t TABLE (id int); INSERT INTO @t VALUES (1); UPDATE @t SET id = 2;"), [])
        self.assertEqual(scan("pgsql", "CREATE TEMP TABLE work (id int); INSERT INTO work VALUES (1);"), [])

    def test_postgres_dollar_quoted_text_without_statements_is_clean(self):
        self.assertEqual(scan("pgsql", "SELECT $note$ plain text $note$ AS note;"), [])

    def test_psql_variables_and_meta_lines_are_not_sql(self):
        text = "\\if :{?execute}\n\\else\n    \\set execute false\n\\endif\nSELECT 1 WHERE :execute;\n"
        self.assertEqual(scan("pgsql", text), [])
        self.assertEqual(scan("tsql", ":setvar execute 0\nSELECT $(execute);\n"), [])


class RiskyOperationsTsql(unittest.TestCase):
    CASES = [
        ("INSERT INTO dbo.t (id) VALUES (1);", "insert"),
        ("UPDATE dbo.t SET id = 2 WHERE id = 1;", "update"),
        ("DELETE FROM dbo.t WHERE id = 1;", "delete"),
        ("MERGE dbo.t AS x USING dbo.s AS y ON x.id = y.id WHEN MATCHED THEN UPDATE SET id = 1;", "merge"),
        ("DROP TABLE dbo.t;", "drop"),
        ("TRUNCATE TABLE dbo.t;", "truncate"),
        ("ALTER TABLE dbo.t ADD c int;", "alter"),
        ("CREATE TABLE dbo.t (id int);", "create"),
        ("GRANT SELECT ON dbo.t TO someuser;", "permissions"),
        ("REVOKE SELECT ON dbo.t FROM someuser;", "permissions"),
        ("EXEC sp_configure 'show advanced options', 1; RECONFIGURE;", "configuration"),
        ("EXEC xp_cmdshell 'dir';", "os commands"),
        ("EXEC (@sql);", "dynamic SQL"),
        ("EXEC sys.sp_executesql @sql;", "dynamic SQL"),
        ("EXEC dbo.my_procedure;", "execute"),
        ("KILL 55;", "maintenance"),
        ("ALTER INDEX ALL ON dbo.t REBUILD;", "alter"),
        ("DBCC SHRINKFILE (1, 100);", "maintenance"),
        ("UPDATE STATISTICS dbo.t;", "update"),
        ("BULK INSERT dbo.t FROM 'c:\\x.csv';", "insert"),
    ]

    def test_each_risky_operation_is_found(self):
        for sql, category in self.CASES:
            with self.subTest(sql=sql):
                self.assertIn(category, categories("tsql", sql))

    def test_mixed_case_and_multiline_are_found(self):
        self.assertIn("delete", categories("tsql", "dElEtE\n   FROM\n   dbo.t\nwhere id = 1"))
        self.assertIn("update", categories("tsql", "uPdAtE\tdbo.t\r\nSET id = 1"))
        self.assertIn("drop", categories("tsql", "DROP\n\nTABLE\ndbo.t"))

    def test_statement_inside_a_string_is_flagged_as_possible_dynamic_sql(self):
        findings = scan("tsql", "DECLARE @s nvarchar(max) = N'DELETE FROM dbo.t WHERE id = 1';")
        self.assertTrue(findings)
        self.assertTrue(all(f.in_string for f in findings))

    def test_line_numbers_point_at_the_statement(self):
        findings = scan("tsql", "SELECT 1;\n\n  DELETE FROM dbo.t;")
        self.assertEqual([(f.line, f.column) for f in findings], [(3, 3)])

    def test_unterminated_block_comment_fails_instead_of_passing(self):
        with self.assertRaises(risk_scan.ScanError):
            scan("tsql", "SELECT 1; /* never closed")


class RiskyOperationsPostgres(unittest.TestCase):
    CASES = [
        ("INSERT INTO t (id) VALUES (1);", "insert"),
        ("UPDATE t SET id = 2 WHERE id = 1;", "update"),
        ("DELETE FROM t WHERE id = 1;", "delete"),
        ("MERGE INTO t USING s ON t.id = s.id WHEN MATCHED THEN DELETE;", "merge"),
        ("DROP TABLE t;", "drop"),
        ("TRUNCATE t;", "truncate"),
        ("ALTER TABLE t ADD COLUMN c int;", "alter"),
        ("CREATE TABLE t (id int);", "create"),
        ("GRANT SELECT ON t TO someuser;", "permissions"),
        ("ALTER SYSTEM SET work_mem = '64MB';", "configuration"),
        ("VACUUM t;", "maintenance"),
        ("REINDEX TABLE t;", "maintenance"),
        ("CALL my_procedure();", "execute"),
        ("SELECT pg_terminate_backend(123);", "maintenance"),
        ("COPY t TO PROGRAM 'ls';", "os commands"),
    ]

    def test_each_risky_operation_is_found(self):
        for sql, category in self.CASES:
            with self.subTest(sql=sql):
                self.assertIn(category, categories("pgsql", sql))

    def test_dollar_quoted_bodies_are_scanned_as_code(self):
        text = "DO $$ BEGIN DELETE FROM t WHERE id = 1; END $$;"
        self.assertIn("delete", categories("pgsql", text))
        tagged = "CREATE FUNCTION f() RETURNS void AS $body$ BEGIN DROP TABLE t; END $body$ LANGUAGE plpgsql;"
        self.assertIn("drop", categories("pgsql", tagged))

    def test_dynamic_sql_inside_a_function_body(self):
        text = "DO $$ BEGIN EXECUTE format('DROP TABLE %I', 'x'); END $$;"
        self.assertIn("dynamic SQL", categories("pgsql", text))

    def test_psql_client_commands_are_flagged(self):
        self.assertIn("os commands", categories("pgsql", "\\! ls\n"))
        self.assertIn("dynamic SQL", categories("pgsql", "SELECT format('VACUUM %I', 'x') \\gexec\n"))
        self.assertIn("external access", categories("pgsql", "\\copy t to 'out.txt'\n"))

    def test_unterminated_dollar_quote_fails_instead_of_passing(self):
        with self.assertRaises(risk_scan.ScanError):
            scan("pgsql", "DO $$ BEGIN DELETE FROM t;")


class RiskyOperationsPowerShell(unittest.TestCase):
    def test_risky_commands_are_found(self):
        cases = [
            ("Remove-Item C:\\x -Recurse", "other"),
            ("Invoke-Sqlcmd -Query 'DELETE FROM dbo.t'", "delete"),
            ("Invoke-DbaQuery -Query 'DROP TABLE dbo.t'", "drop"),
            ("Invoke-Expression $cmd", "dynamic SQL"),
            ("Stop-Service MSSQLSERVER", "os commands"),
        ]
        for text, category in cases:
            with self.subTest(text=text):
                self.assertIn(category, categories("powershell", text))

    def test_read_only_powershell_is_clean(self):
        self.assertEqual(scan("powershell", "Get-DbaLastBackup -SqlInstance $SqlInstance | Select-Object Database"), [])

    def test_comments_are_ignored(self):
        self.assertEqual(scan("powershell", "# Remove-Item C:\\x\n<# Invoke-Expression $x #>\nGet-Date"), [])

    def test_limits_are_described_for_every_language(self):
        for language in ("tsql", "pgsql", "powershell", "bash", "python"):
            self.assertIn(language, risk_scan.SCAN_LIMITS)
        self.assertIn("not parsed", risk_scan.SCAN_LIMITS["powershell"])


if __name__ == "__main__":
    unittest.main()
