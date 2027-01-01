# Script header reference

Every script starts with a comment block that tells a reader what the script does, whether it's safe, and who to ask about it. The checker reads this block, the website lists scripts from it, and reviewers rely on it to decide what to look at first. This page is the one place that defines the fields, so the templates, the pull request form and the issue forms all point here.

The templates in the templates folder already contain every field. Copy one, replace each value in angle brackets, and delete the notes under the header.

## The fields

| Field | What to write | Why it's needed |
|---|---|---|
| Script name | A short name in everyday words, for example Blocked sessions. | It becomes the title on the website and in the catalog. |
| Author | Your name, or the name you want credited. | Credit for the work, and a name for reviewers to thank. |
| Contact | An email address, a GitHub noreply address, or a GitHub handle such as @yourname. | Readers need someone to ask about a script or report a problem to. See the note on privacy below. |
| Description | One or two sentences on what the script does, for example "Lists the most recent full, differential and log backup for each database." | It is the summary people read before deciding whether to run it. |
| Language | T-SQL, PostgreSQL SQL, PL/pgSQL, PowerShell, Bash or Python. | It tells a reader what they need to run it, and tells the checker how to read it. |
| Supported versions | The versions it should work on, for example SQL Server 2016 and later or PostgreSQL 12 and later. | People choose scripts by their server version. |
| Tested on | The versions you actually ran it on, for example SQL Server 2022. Write Not tested and the reason if you didn't. | Supported is what you expect to work, and tested is what you know works. The two are kept apart so nobody is told something was tested when it wasn't. |
| Safety label | Exactly Read-only or Makes changes. | The first thing a reader checks. The [script safety rules](script-safety-rules.md) explain how to choose. |
| Changes made | None, or a list from the table below. | It says what the script can change, and the checker compares it with the code. |
| Required permissions | The smallest set that works, for example VIEW SERVER STATE. | Readers can run the script with a low-privilege login instead of an admin one. |
| Dependencies | None, or what it needs, such as the dbatools or SqlServer PowerShell modules, a SQL Server feature, a PostgreSQL extension such as pg_stat_statements, or a command line tool. | It saves the reader from finding out halfway through a run. |
| Usage | How to run it and which values to change. | A reader should be able to run the script from this line alone. |
| Expected output | The columns or messages it returns, described without real data. | It lets a reader check the result and spot when something is off. |
| Risks | Load, blocking, sensitive output, and anything that can't be undone. Write Low, and why, if there is little. | The honest warning that the label alone can't give. |
| Original source | None if you wrote it. Otherwise a link or a name for where it came from. | Credit, and a way to check the license. |
| Original license | Only when the source isn't None. The license of the original, for example MIT. | Some licenses can't be mixed into this repository. See the [licensing guide](licensing-and-attribution.md). |
| Last updated date | The date in the format YYYY-MM-DD. | People trust a recently updated script more, and it shows what changed since they last looked. |

## Values for Changes made

Write None for a Read-only script. For a script that makes changes, list every kind of change it can make, separated by commas. You can add a short note in brackets, such as other (stops a SQL Server Agent job).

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

If you're not sure which word fits, pick the closest one and explain in Risks. Reviewers would rather see a generous list than a short one.

## Comment style for each language

The header must be the first comment in the file. For SQL, use a block comment. For PowerShell, use a block comment too, and a `#Requires` line may come before it. For Bash and Python, use `#` lines at the top, after the shebang line.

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

A value can continue onto the next line. Start the continuation line with spaces and keep writing.

## Version rules

Supported versions and Tested on have to name the platform of the folder the script is in, with a version number, for example SQL Server 2019 or PostgreSQL 15. That is how the checker and the website know what the script is for. Tested on may instead begin with Not tested, followed by the reason.

If you can only test some of the versions you support, list the ones you tested under Tested on and leave the rest out. The reviewer and the pull request will record what was tested, and nothing else should be claimed.

## Your contact becomes public

Anything in a header is published with the script, and Git keeps it in the history forever, so deleting it later won't remove it from copies or old commits. If you don't want a personal email address public, use a GitHub handle such as @yourname, or the noreply address that GitHub gives you under Settings and then Emails, which looks like 12345+yourname@users.noreply.github.com. The secret checks ignore email addresses, so any of these is fine.

Contact details are never shown on the website or in the catalog. They exist so a person reading the file can reach you.

## Placeholders

Angle brackets mark text to replace. The checker rejects a header that still has a whole value in angle brackets, or words like TODO and TBD, or dates written as YYYY-MM-DD. The example address forms such as name@example.com are also treated as placeholders, so use a real contact.

## Checking your header

Run the checker. It names the file, the line and the field.

```bash
python3 tools/check_scripts.py
```

The [automated checks guide](automated-checks.md) explains every check, and the [catalog and website guide](catalog-and-site.md) shows how the header fields are used.
