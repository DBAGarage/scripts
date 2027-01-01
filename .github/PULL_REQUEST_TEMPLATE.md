<!--
Thanks for contributing. Fill in what applies and delete what doesn't. Comments like this one don't show up in the pull request.
A documentation-only change can skip the script details and the testing sections.
The full guides are in the docs folder, starting with docs/how-to-contribute.md.
-->

## Related issue

<!-- For example "Closes #12" or "Relates to #12". Write None if there isn't one. -->

## What this changes and why

<!-- One or two sentences. What does it do, and what prompted it? -->

## Type of change

- [ ] New script
- [ ] Change to an existing script
- [ ] Documentation only
- [ ] Tooling, workflows or settings

## Script details

<!-- Skip this whole section for a documentation-only change. These answers should match the script header. -->

### Files and platform

<!-- Each script path, and whether it is for SQL Server, PostgreSQL, or one of each. -->

### Language

<!-- T-SQL, PostgreSQL SQL, PL/pgSQL, PowerShell, Bash or Python. -->

### Supported versions

<!-- For example SQL Server 2016 and later, or PostgreSQL 12 and later. -->

### Safety label

<!-- Write Read-only or Makes changes. See docs/script-safety-rules.md if you aren't sure. -->

### What it changes

<!-- Write None for a read-only script. Otherwise list each kind of change it can make, such as delete, update, insert, drop, truncate, alter, permissions, configuration, dynamic SQL or other. Say how it previews the change and what can't be undone. -->

### Required permissions

<!-- The smallest set that works, for example VIEW SERVER STATE or the pg_monitor role. -->

### Dependencies

<!-- None, or the PowerShell modules, SQL Server features, PostgreSQL extensions and tools it needs. -->

### Known risks

<!-- Load, blocking, sensitive output, and anything that can't be undone. Write Low, and why, if there is little. -->

## Testing

<!-- Skip this section for a documentation-only change. Don't claim a test that you didn't run. docs/review-checklist.md shows how to set up a throwaway instance. -->

### Versions tested

<!-- The platform and exact version of each one, for example SQL Server 2022 or PostgreSQL 16. -->

### Setup

<!-- Operating system or container image, edition, any extensions or modules, and the permissions of the login you used. -->

### Expected and actual results

<!-- What you expected, and what happened. For a script that makes changes, include what the preview showed and what you checked afterwards. -->

### Not tested

<!-- Versions or platforms you couldn't test, and why. Write None if you tested everything the header says. -->

## Checklist

- [ ] The script is in the right platform and topic folder, and its name follows docs/file-naming-and-layout.md.
- [ ] The header is complete, and it matches this form.
- [ ] I ran `python3 tools/check_scripts.py` and it passes.
- [ ] I removed credentials, private data, real server names and exported data, from the script and from this pull request.
- [ ] I updated the documentation that this change affects, or nothing needed updating.
- [ ] I understand that a script that changes things, or that the checker flags, needs an approving review from a designated reviewer on the latest commit, and that a label or a box on this form doesn't replace it.

## Rights to share this work

- [ ] I wrote this, or I have the right to submit it under the MIT license.
- [ ] It doesn't contain my employer's or a client's confidential or proprietary material.
- [ ] Anything adapted from elsewhere is credited in the header, with its source and license. I didn't use code under a license such as the GPL, or with terms like "no redistribution".
