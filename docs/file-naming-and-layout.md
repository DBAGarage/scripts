# File naming and layout

The checker enforces the folder and file rules on this page. A script that breaks one fails the check with a message that says what to change.

## Where scripts go

Scripts live three folders deep, in the platform folder, then the topic folder, then the language folder.

```text
sql-server/<topic>/<language>/<script-name>.<extension>
postgres/<topic>/<language>/<script-name>.<extension>
```

The platform is `sql-server` or `postgres`. The topic is a feature or a job. The [how-to guide](how-to-contribute.md#step-4-pick-the-folder) lists the topics and helps you choose when two fit, and `tools/layout.py` defines them, so a new topic starts there.

The language folder holds every script in that language for the topic. Put scripts directly in it, with no deeper folders.

| Platform | Language folder | Extension | Language line in the header |
|---|---|---|---|
| sql-server | t-sql | .sql | T-SQL |
| sql-server | powershell | .ps1 | PowerShell |
| postgres | sql | .sql | PostgreSQL SQL or PL/pgSQL |
| postgres | bash | .sh | Bash |
| postgres | powershell | .ps1 | PowerShell |

The checker makes the folder, the extension and the header agree, so a .ps1 file in a t-sql folder fails with a message that names the right folder. A language folder is created with the first script in it. Files other than scripts and README.md files, including Windows batch files, are refused in the platform folders, because PowerShell covers the same jobs and the checks can read it. A new language, such as Python, starts with an issue and a small change to `tools/layout.py`.

A script belongs to one platform. If an idea works on both, write one script for each with the same file name. The catalog adds the platform to the id when a name is used on both platforms, and the language when a name is used in two languages on one platform.

## Folder names

Folder names are lowercase with hyphens between words, for example `sql-server`, `postgres`, `health-checks` and `always-on`. Don't use `sqlserver`, `SQLServer`, `sql_server` or `PostgreSQL`, and for languages don't use `tsql`, `TSQL`, `psql` or `PowerShell`. The checker tells you the right spelling if you try another one. The folder is `postgres` rather than `postgresql` because that is the short name people type, as in `psql`.

Lowercase matters because Linux is case sensitive and Windows and macOS aren't. `SQL-Server` and `sql-server` are two folders on the build server and one on your laptop, so a script that looks fine locally can land in the wrong place. The website also links to these paths, and one spelling gives one link.

Capitals are refused only in script folder and file names, and other files keep names such as `README.md` and `LICENSE`. The checker fails any two paths in the repository that differ only by case, such as `docs/Guide.md` and `docs/guide.md`, because a clone on Windows or macOS would lose one of them. The pre-commit hooks catch this on your computer. Capitals inside a script are fine, for example upper case SQL keywords.

## File names

Use lowercase words joined with hyphens, with no spaces, capitals or underscores, and keep the name to 60 characters or fewer. Say what the script does, and don't repeat the platform or folder. The file name is also the script's id on the website, so changing it later breaks links.

| Good | Not good |
|---|---|
| blocking-sessions.sql | Blocking Sessions.sql |
| last-backup.ps1 | sql-server-last-backup.ps1 |
| active-queries.sql | GetActiveQueries.sql |

A hyphen is safe in a file name because the name is never used inside the database. Underscores belong inside scripts, as the next section explains.

The extension is lowercase and matches the language folder, as the table under [Where scripts go](#where-scripts-go) shows.

## Names inside your scripts

Names inside a script behave differently on the two platforms. PostgreSQL turns an unquoted name into lowercase, so a table created as BlockedSessions is stored as blockedsessions, and a quoted "BlockedSessions" later can't find it. SQL Server keeps the case you write. A default install ignores case, but a case sensitive database rejects dbo.blockedsessions when the table is dbo.BlockedSessions, and Sys.Databases when the view is sys.databases. A script that works on a default install can fail on a server set up differently.

Two habits work on both platforms.

1. When you read something that already exists, such as a system view or a column, write it exactly as it is spelled where it is defined, for example `sys.dm_exec_requests` and `pg_stat_activity`.
2. When you create something, such as a temporary table, variable, function or column alias, use lowercase words joined with underscores. Don't add quotes or brackets just to keep capitals. Use underscores and not hyphens, because a hyphen can't be part of an unquoted name in either database.

```sql
-- SQL Server
SELECT session_id, blocking_session_id
INTO #blocked_sessions
FROM sys.dm_exec_requests
WHERE blocking_session_id <> 0;

-- PostgreSQL
CREATE TEMP TABLE blocked_sessions AS
SELECT pid, wait_event
FROM pg_stat_activity
WHERE wait_event_type = 'Lock';
```

If a script builds a name into dynamic SQL, quote it with `QUOTENAME` in SQL Server or the `%I` format in PostgreSQL, so an unusual name can't break the statement or change what it does.

The checker can't judge names inside a script, so reviewers look for them using the [review checklist](review-checklist.md).

## Everything else in the repository

| Folder | What is in it |
|---|---|
| docs | Guides for contributors and maintainers. The [docs index](README.md) lists them. |
| templates | The script templates. They aren't part of the catalog. |
| tools | The checker, the approval gate and the catalog listing. |
| tests | Unit tests for the tools, with fixtures in tests/fixtures. Fixtures aren't part of the catalog. |
| .github | Issue forms, the pull request template, the workflows, CODEOWNERS and the list of designated reviewers. |

Keep scripts out of these folders. The checker rejects a script file that isn't in a platform, topic and language folder, apart from the templates, tests and tools.
