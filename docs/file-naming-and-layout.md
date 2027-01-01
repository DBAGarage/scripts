# File naming and layout

A consistent layout makes scripts easy to find and lets the tools know where they are. The checker enforces everything on this page, so a script that breaks a rule fails the check with a message that says what to change.

## Where scripts go

Scripts live two folders deep, in the platform and then the task.

```text
sqlserver/<task>/<script-name>.<extension>
postgres/<task>/<script-name>.<extension>
```

The platform is sqlserver or postgres. The task is one of backup, maintenance, monitoring, performance or security. Scripts go directly in the task folder, with no deeper folders, so that the website and the catalog can list them without guessing. Each task folder has a short README that the repository keeps for the folder, and the README files aren't scripts.

A script belongs to one platform. If an idea works on both, write one script for each and use the same file name, so that people can find the pair.

## File names

Use lowercase words joined with hyphens, no spaces, no capitals and no underscores, and keep the name to 60 characters or fewer. Say what the script does, and don't repeat the platform or the folder, because both are already in the path. The file name is also the script's id on the website, so it can't change later without breaking links.

| Good | Not good |
|---|---|
| blocking-sessions.sql | Blocking Sessions.sql |
| last-backup.ps1 | sqlserver_last_backup.ps1 |
| active-queries.sql | GetActiveQueries.sql |

The extension matches the language, which means `.sql` for T-SQL and PostgreSQL, `.ps1` for PowerShell, `.sh` for Bash and `.py` for Python.

## Everything else in the repository

| Folder | What is in it |
|---|---|
| docs | Guides for contributors and maintainers. The [docs index](README.md) lists them. |
| templates | The script templates. They aren't part of the catalog. |
| tools | The checker, the approval gate and the catalog listing. |
| tests | Unit tests for the tools, with their fixtures in tests/fixtures. Fixtures aren't part of the catalog. |
| .github | Issue forms, the pull request template, the workflows, CODEOWNERS and the list of designated reviewers. |

Keep scripts out of these other folders. The checker rejects a script file that isn't in a platform and task folder, apart from the templates, the tests and the tools.
