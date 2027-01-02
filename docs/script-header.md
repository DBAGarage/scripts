# Script header reference

Every script starts with a comment block that says what it does, whether it is safe to run and who to ask about it. The checker, the website and reviewers all read it.

Copy a [template](../templates/), replace each value in angle brackets and delete the notes under the header.

## The fields

| Field | What to write |
|---|---|
| Script name | A short name in everyday words, for example Blocked sessions. It is the title on the website. |
| Author | Your name, or the name you want credited. |
| Contact | An email address, a GitHub noreply address, or a GitHub handle such as @yourname. It becomes public (see below). |
| Description | One or two sentences on what the script does. |
| Language | T-SQL, PostgreSQL SQL, PL/pgSQL, PowerShell or Bash. It has to match the language folder the script is in. |
| Supported versions | The versions it should work on, with the platform name, for example SQL Server 2016 and later. |
| Tested on | Only the versions you ran it on, named the same way, for example SQL Server 2022. If you ran none, write Not tested and the reason. |
| Safety label | Exactly Read-only or Makes changes. The [script safety rules](script-safety-rules.md) explain how to choose. |
| Changes made | None, or a list from the table below. The checker compares it with the code. |
| Required permissions | The smallest set that works, for example VIEW SERVER STATE. |
| Dependencies | None, or what it needs, such as dbatools, a PostgreSQL extension like pg_stat_statements, or a command line tool. |
| Usage | How to run it and which values to change. A reader should be able to run the script from this line alone. |
| Expected output | The columns or messages it returns, described without real data. |
| Risks | Load, blocking, sensitive output, and anything that can't be undone. If the risk is small, write Low and say why. |
| Original source | None if you wrote it. Otherwise a link or a name for where it came from. |
| Original license | Needed only when the source is not None. Some licenses can't be used here (see the [licensing guide](licensing-and-attribution.md)). |
| Last updated date | The date as YYYY-MM-DD. |

## Values for Changes made

Write None for a Read-only script. Otherwise list every kind of change the script can make, separated by commas. You can add a short note in brackets, such as other (stops a SQL Server Agent job).

| Value | Use it when the script |
|---|---|
| insert, update, delete, merge | Adds, changes or removes rows. |
| create, alter, drop | Creates, changes or removes objects, such as tables, indexes, jobs and roles. |
| truncate | Empties a table. |
| permissions | Grants, revokes or denies rights, or changes role membership. |
| configuration | Changes a server, database or session setting that outlives the script. |
| maintenance | Runs index rebuilds, statistics updates, vacuum, reindex, checks or shrinks. |
| os commands | Runs operating system commands. |
| dynamic SQL | Builds SQL text at run time and runs it. |
| execute | Runs stored procedures or anonymous blocks whose effects the script can't see. |
| external access | Reads or writes files, linked servers or outside addresses. |
| other | Changes something else, for example ending a session or stopping a service. |

If you are unsure, list the closest value and explain in Risks. The checker fails when it finds a change the list leaves out, so a longer list is safer.

## Comment style for each language

The header must be the first comment in the file. In SQL and PowerShell use a block comment (PowerShell allows a `#Requires` line before it). In Bash use `#` lines at the top, after the shebang line. A value can continue on an indented next line.

```sql
/*
Script name: Blocked sessions
Author: Jane Example
...
*/
```

```powershell
<#
Script name: Last backup
Author: Jane Example
...
#>
```

```bash
#!/usr/bin/env bash
# Script name: Example
# Author: Jane Example
# ...
```

## Your contact becomes public

Everything in a header is published and stays in the Git history, so deleting it later does not remove it from copies. If you don't want a personal email address public, use a GitHub handle or the noreply address under Settings, then Emails, which looks like 12345+yourname@users.noreply.github.com. The website and the catalog do not show contact details.

## Checking your header

Angle brackets mark text to replace. The checker rejects a value that is still entirely in angle brackets, TODO, TBD, the date YYYY-MM-DD, and example addresses such as name@example.com. Run it to see the file, line and field for each problem.

```bash
python3 tools/check_scripts.py
```

The [automated checks guide](automated-checks.md) explains each check.
