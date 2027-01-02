# Scope, triage and project status

This page covers what the project accepts, how issues and pull requests are handled, and what the labels mean. DBA Garage is run by volunteers, so there are no response times.

## What is in scope

A script fits when it is for SQL Server or PostgreSQL, belongs in a topic and language folder (see the [file naming and layout guide](file-naming-and-layout.md)), does a clear job its header can describe, and can be reviewed and tested by someone else. SQL Server scripts can be T-SQL or PowerShell. PostgreSQL scripts can be SQL and PL/pgSQL, Bash or PowerShell. Another language needs a new language folder, so a maintainer decides that on an issue before anyone writes the script. Windows batch files aren't accepted, because PowerShell covers the same jobs and the checks can read it.

A maintainer will say early if a script is a poor fit. These usually are:

- Other database platforms, such as MySQL, which was removed. To suggest a platform, open an issue and say who would review it.
- Scripts from a paid product, or with a license that is incompatible with MIT.
- Applications, frameworks and long automation projects. Small helper scripts are welcome.
- Scripts whose risk outweighs their benefit, or that a header can't describe honestly.
- Help with a specific server problem. The tracker isn't a support desk.

## Issues

Use "Request a script" to suggest a script and "Report a problem" for a bug or gap in a script or the documentation. Blank issues are off so each one has the details a maintainer needs. Report security problems privately, as the [security policy](../SECURITY.md) explains, and never paste credentials, real server names or real data into an issue. New issues start as "status: needs triage", and a maintainer adds the platform label.

## Pull requests

A maintainer reviews each pull request and follows the [review and testing checklist](review-checklist.md) for scripts. Script changes need passing checks first, and risky changes need the approval described in the [automated checks guide](automated-checks.md).

## Status labels

A maintainer sets these as an item moves along.

| Label | Meaning |
|---|---|
| status: needs triage | New and not read yet. |
| status: needs info | A maintainer asked a question and is waiting for the reply. |
| status: ready | Agreed, in scope and free to pick up. Comment on it to claim it. |
| status: in progress | Someone is working on it. |
| status: in review | A pull request is open and waiting for review or changes. |
| status: needs owner decision | It needs a choice only the project owner can make, such as scope, rights or a launch question. |
| status: blocked | It can't move until something else happens. The comments say what. |

An item is finished when its pull request is merged or the issue is closed, with a comment saying why if it closed without a change.

## Other labels

| Label | Meaning |
|---|---|
| platform: sql server, platform: postgresql | The platform the item concerns. |
| script request | A request for a new script. |
| area: automation, area: community, area: launch, area: script safety, area: security | The part of the project the item concerns. |
| review: extra approval needed | A note that a designated reviewer has to approve. The "Risky change approval" check enforces that, and adding or removing the label doesn't change it. |
| good first issue, help wanted | Good places to start. |
| launch-blocker | Items that had to be settled before the repository went public. |
| bug, enhancement, documentation, question, accessibility | The kind of item. |
| duplicate, invalid, wontfix | Why an item was closed without a change. |
| dependencies | Updates to tools and workflow actions. |

## What to expect

Maintainers try to acknowledge new items, but there are no set times. An item that waits on you for a long time may be closed with a note, and you can reopen it. To raise a concern about how an item was handled, comment on it or send a private report as described in the [code of conduct](../CODE_OF_CONDUCT.md).
