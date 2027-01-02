<!--
Delete what doesn't apply. Comments don't appear in the pull request.
A documentation-only change can skip "Script details" and "Testing".
See docs/how-to-contribute.md.
-->

## Related issue

<!-- "Closes #12", "Relates to #12" or None. -->

## What this changes and why

<!-- One or two sentences. -->

## Type of change

- [ ] New script
- [ ] Change to an existing script
- [ ] Documentation only
- [ ] Tooling, workflows or settings

## Script details

<!-- Match the script header. -->

### Files and platform

<!-- Script paths, and SQL Server, PostgreSQL or both. -->

### Language

<!-- T-SQL, PostgreSQL SQL, PL/pgSQL, PowerShell or Bash. It matches the language folder. -->

### Supported versions

<!-- For example SQL Server 2016 and later. -->

### Safety label

<!-- Read-only or Makes changes. See docs/script-safety-rules.md. -->

### What it changes

<!-- None if read-only. Otherwise list each kind: delete, update, insert, drop, truncate, alter, permissions, configuration, dynamic SQL or other. Say how it previews the change and what can't be undone. -->

### Required permissions

<!-- The smallest set that works, for example VIEW SERVER STATE or pg_monitor. -->

### Dependencies

<!-- None, or the modules, features, extensions and tools it needs. -->

### Known risks

<!-- Load, blocking, sensitive output and anything irreversible. Write Low, and why, if minimal. -->

## Testing

<!-- Don't claim a test you didn't run. See docs/review-checklist.md for a throwaway instance. -->

### Versions tested

<!-- Platform and exact version, for example SQL Server 2022 or PostgreSQL 16. -->

### Setup

<!-- Operating system or container image, edition, extensions or modules, and the login's permissions. -->

### Expected and actual results

<!-- What you expected and what happened. For a script that makes changes, include the preview and your check afterward. -->

### Not tested

<!-- Versions or platforms you couldn't test, and why, or None. -->

## Checklist

- [ ] The folder and file name follow docs/file-naming-and-layout.md.
- [ ] The header is complete and matches this form.
- [ ] I ran `python3 tools/check_scripts.py` and it passes.
- [ ] I removed credentials, private data, real server names and exported data from the script and this pull request.
- [ ] I updated the affected documentation, or none needed updating.
- [ ] I understand that a script that changes things, or that the checker flags, needs an approving review from a designated reviewer on the latest commit, which a label or box on this form doesn't replace.

## Rights to share this work

- [ ] I wrote this, or I have the right to submit it under the MIT license.
- [ ] It contains no confidential or proprietary material from my employer or a client.
- [ ] Anything adapted from elsewhere is credited in the header with its source and license, and isn't under the GPL or terms such as "no redistribution".
