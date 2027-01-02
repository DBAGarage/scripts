# The catalog and the website

The Scripts section of [dbagarage.com](https://dbagarage.com) lists the scripts in this repository. This page covers how the two connect and what the website has to change.

## How the website gets its scripts

The website doesn't read this repository. Its script list is a hand-maintained file in the website's own repository, and each entry links to a file here, such as `sqlserver/performance/blocking-sessions.sql`. That is the old folder layout, and the scripts haven't been added here yet, so the links don't open a file.

The layout here is therefore a contract with the site.

- The folder path is the platform and the topic, which the site calls the category. The platform folders are sql-server and postgres. The topic folders are in tools/layout.py and the [how-to guide](how-to-contribute.md#step-4-pick-the-folder).
- The file name without its extension is the script's id in the listing tool, so renaming a file changes the id and breaks the site's link. Ten of the twelve scripts on the site use their file name as the id. The two PostgreSQL scripts for active queries and unused indexes use ids that start with pg-. When a file name is used on both platforms, the listing tool prefixes each id with its platform folder.
- Existing header field names are unchanged. New fields are additions.

## What the website's list has to change

The list is in another repository, so this page records only what it needs. The changes go together and can wait until the scripts are added here.

- Change the platform id `sqlserver` to `sql-server`, in the platform list and in each SQL Server script. The id `postgres` stays.
- Replace the category list, which has five names today, with the topics Always On, Backup & Recovery, Change Data Capture, Health checks, Maintenance, Performance, Replication, Security and Troubleshooting. Monitoring was merged into Health checks. The site needs only the topics that hold scripts.
- Change each script's `file` to its new path. The table below suggests where the twelve scripts could go. Each script has its own tracking issue, #37 to #48.
- The listing tool's site format now adds a `tags` list to each script (topic, language and safety label), so the site can show language tags without anyone writing them twice.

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

## What each header field becomes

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

The site doesn't use Language, Tested on, Changes made, Dependencies, Original source or Original license yet. They stay required because reviewers and readers need them.

## Listing the catalog from the scripts

The listing tool reads the headers of scripts that pass the checks, skips any whose header fails (with a warning that names the file), and never shows contact details.

```bash
python3 tools/catalog.py
python3 tools/catalog.py --format json
python3 tools/catalog.py --format site
```

These print a Markdown table, every header field as JSON, and the fields in the shape of the website's list. The site could be generated this way if its maintainers want that. Nothing here depends on the site, and the site doesn't depend on the tool.

## Changes that need a site change first

Renaming a platform or topic folder, renaming a script file and changing an existing header field name each break the site. Tell the site's maintainers first and agree a matching change. Adding a field, a topic or a script doesn't break it, although the site has to add a new topic to its category list before the script appears in the right filter.
