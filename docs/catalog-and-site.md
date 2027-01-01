# The catalog and the website

The Scripts section of [dbagarage.com](https://dbagarage.com) shows the scripts in this repository. This page explains how the two fit together today, what the header fields turn into on the site, and the small listing tool that reads the catalog from the scripts themselves.

## How the website gets its scripts today

The website doesn't read this repository automatically. Its script list is a hand-maintained file in the website's own repository, where each script has an id, a name, a platform, a category, a safety label, a summary, a version, a date, the permissions it needs and the code. Each script also links back to its file here, at an address like `sqlserver/performance/blocking-sessions.sql` under the main branch. That is the old folder layout. The folders were renamed after the list was written, and the scripts themselves haven't been added to this repository yet, so the links on the site don't open a file until both of those are sorted out. The section after the next one says what the site's list has to change.

That is why the layout in this repository is treated as a contract with the website.

- The folder path is the platform and the topic. The platform folders are sql-server and postgres, and the topic folders are listed in tools/layout.py and in the [how-to guide](how-to-contribute.md#step-4-pick-the-folder). The website calls the topic the category.
- The file name, without its extension, is the script's id in the listing tool, so renaming a file changes the id and breaks the link on the site. Ten of the twelve scripts on the site today use their file name as the id. The other two, the PostgreSQL active queries and unused indexes scripts, have ids that start with pg-, because the site's list is written by hand. When a file name is used on both platforms, the listing tool gives each one its platform folder as a prefix so that no two ids match.
- The header field names used by the old header template are unchanged, and the new fields are additions, so nothing the site relies on has moved.

## What the website's list has to change

The website's list is in another repository, so this page only records what it needs. The changes go together, and they can wait until the scripts are added to this repository, because the links don't open anything before that.

- The platform id `sqlserver` becomes `sql-server` in the platform list, and in the platform of each SQL Server script. The id `postgres` stays.
- The category list has five names, and the topics are now Always On, Backup & Recovery, Change Data Capture, Health checks, Maintenance, Performance, Replication, Security and Troubleshooting. The Monitoring category was merged into Health checks. Only the topics that hold scripts need to show on the site.
- The `file` of each script changes to its new path. The table below is a suggestion for where the twelve scripts on the site could go, and the final choice belongs with the launch scope decision on issue #4.
- The listing tool's site format now includes a `tags` list for each script, taken from the topic, the language and the safety label, so the site can show language tags without anyone writing them twice.

| Script on the site | Suggested file |
|---|---|
| blocking-sessions | sql-server/troubleshooting/blocking-sessions.sql |
| top-queries-cpu | sql-server/performance/top-queries-cpu.sql |
| missing-indexes | sql-server/performance/missing-indexes.sql |
| wait-stats-snapshot | sql-server/performance/wait-stats-snapshot.sql |
| backup-history | sql-server/backup/backup-history.sql |
| index-fragmentation | sql-server/maintenance/index-fragmentation.sql |
| index-maintenance | sql-server/maintenance/index-maintenance.sql |
| orphaned-users | sql-server/security/orphaned-users.sql |
| file-space | sql-server/health-checks/file-space.sql |
| pg-active-queries | postgres/troubleshooting/active-queries.sql |
| pg-unused-indexes | postgres/performance/unused-indexes.sql |
| tables-needing-vacuum | postgres/maintenance/tables-needing-vacuum.sql |

## What each header field turns into

| Header field | On the website |
|---|---|
| Script name | The name |
| Description | The summary |
| Supported versions | The version |
| Required permissions | The permissions |
| Safety label | Read-only is shown as read, and Makes changes as write |
| Last updated date | The date it was updated |
| Folder | The platform and the category |
| Usage, Expected output and Risks | The notes and what it returns |

The fields the website doesn't use yet are Language, Tested on, Changes made, Dependencies, Original source and Original license. They're still required, because reviewers and readers need them, and the site can start showing them whenever it wants to.

## Listing the catalog from the scripts

The listing tool reads the headers of the scripts that pass the checks and prints the catalog. It never shows contact details, and it skips any script whose header doesn't pass, with a warning that names the file.

```bash
python3 tools/catalog.py
python3 tools/catalog.py --format json
python3 tools/catalog.py --format site
```

The first command prints a Markdown table of scripts. The second prints every header field as JSON. The third prints the fields in the same shape as the website's list, so the site can be generated from the repository when its maintainers decide they want that. Nothing in the repository depends on the site, and the site doesn't depend on the tool.

## Changes that would need the website to change

If a change to this repository would break the site, it needs a matching site change first. That means renaming a platform or topic folder, renaming a script file, or changing the existing header field names. The site's maintainers should be told before any of these happen. Adding a new field, a new topic or a new script doesn't break the site, although the site has to add the topic to its category list before the script shows up in the right filter.
