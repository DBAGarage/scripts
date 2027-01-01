# File naming and layout

A consistent layout makes scripts easy to find and lets the tools know where they are. The checker enforces the folder and file rules on this page, so a script that breaks one fails the check with a message that says what to change.

## Where scripts go

Scripts live two folders deep, in the platform and then the topic.

```text
sql-server/<topic>/<script-name>.<extension>
postgres/<topic>/<script-name>.<extension>
```

The platform is sql-server or postgres. The topic is a feature or a job, and the list is in the [how-to guide](how-to-contribute.md#step-4-pick-the-folder), which also says how to choose when two fit. The single list that the checker, the website listing and the folder READMEs all follow is tools/layout.py, so a new topic starts there. Scripts go directly in the topic folder, with no deeper folders, so that the website and the catalog can list them without guessing. Each topic folder has a short README that the repository keeps for the folder, and the README files aren't scripts.

There are no folders for languages. The language is a required header field and the file extension already shows it, so the catalog hands it to the website as a tag. A folder per language would also split a topic in two places, so someone looking for the change data capture scripts would have to open a T-SQL folder and a PowerShell folder to see them all.

A script belongs to one platform. If an idea works on both, write one script for each and use the same file name, so that people can find the pair. The catalog tool keeps the two apart by adding the platform to the id when a name is used on both.

## Folder names

Every folder name is lowercase, and a name with more than one word joins them with a hyphen, the same way file names do. The platform folders are sql-server and postgres, and not sqlserver, SQLServer, sql_server or PostgreSQL. The topic folders follow the same rule, for example health-checks and always-on. The checker tells you which spelling to use if you try another one.

There are three reasons for this. Linux is case sensitive and Windows and macOS aren't, so SQL-Server and sql-server are two folders on the build server and one folder on your laptop, and a script can look fine on your computer and end up in the wrong place in the pull request. Capital letters also allow two spellings of the same folder, which is how a repository ends up with two of them. The website links to these paths too, so a folder name is part of what it depends on, and one spelling means one link.

The postgres folder isn't called postgresql because postgres is the short name people type, as in the psql client and the postgres user.

Capital letters are refused in the folder and file names of scripts. Other files keep the names people expect, such as README.md and LICENSE, but the checker fails a pull request that has a path matching another path apart from capital letters, such as docs/Guide.md next to docs/guide.md, because a clone on Windows or macOS would quietly lose one of them. The pre-commit hooks catch the same thing on your own computer. This is about paths only. Capitals inside a script are fine, for example SQL keywords written in upper case, or a name that a system catalog spells that way.

## File names

Use lowercase words joined with hyphens, no spaces, no capitals and no underscores, and keep the name to 60 characters or fewer. Say what the script does, and don't repeat the platform or the folder, because both are already in the path. The file name is also the script's id on the website, so it can't change later without breaking links.

| Good | Not good |
|---|---|
| blocking-sessions.sql | Blocking Sessions.sql |
| last-backup.ps1 | sql-server-last-backup.ps1 |
| active-queries.sql | GetActiveQueries.sql |

A file name is never used as a name inside the database, so a hyphen is safe here, and it's the usual way to separate words in a web address, which is where these names end up on the website. Using one separator everywhere means nobody has to guess. Underscores belong inside the scripts, as the next section explains.

The extension is lowercase and matches the language, which means `.sql` for T-SQL and PostgreSQL, `.ps1` for PowerShell, `.sh` for Bash and `.py` for Python.

## Names inside your scripts

The rules above are about paths. Names inside a script are a separate problem, and they're where SQL Server and PostgreSQL really do behave differently. PostgreSQL turns an unquoted name into lowercase, so a table created as BlockedSessions is stored as blockedsessions, and a later reference to "BlockedSessions" in quotes can't find it. SQL Server keeps the case you write, and whether BlockedSessions and blockedsessions are the same object depends on the database's collation. A default install ignores case, but a database with a case sensitive collation rejects dbo.blockedsessions when the table is dbo.BlockedSessions, and even Sys.Databases when the view is sys.databases. A script that works on a default install can fail on a server that was set up differently.

Two habits work on both platforms. When you read something that already exists, such as a system view or a column, write it exactly as it's spelled where it's defined, for example sys.dm_exec_requests and pg_stat_activity, because a case sensitive server treats another spelling as another name. When you create something yourself, such as a temporary table, a variable, a function or a column alias, use lowercase words joined with underscores, and don't add quotes or brackets just to keep capital letters. Underscores are the separator here, and not hyphens, because a hyphen can't be part of an unquoted name in either database.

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

If a script builds a name into dynamic SQL, quote it with QUOTENAME in SQL Server or the %I format in PostgreSQL, so that an unusual name can't break the statement or change what it does.

The checker can't tell a good name from a bad one inside a script, so the reviewer looks for this, using the [review checklist](review-checklist.md).

## Everything else in the repository

| Folder | What is in it |
|---|---|
| docs | Guides for contributors and maintainers. The [docs index](README.md) lists them. |
| templates | The script templates. They aren't part of the catalog. |
| tools | The checker, the approval gate and the catalog listing. |
| tests | Unit tests for the tools, with their fixtures in tests/fixtures. Fixtures aren't part of the catalog. |
| .github | Issue forms, the pull request template, the workflows, CODEOWNERS and the list of designated reviewers. |

Keep scripts out of these other folders. The checker rejects a script file that isn't in a platform and topic folder, apart from the templates, the tests and the tools.
