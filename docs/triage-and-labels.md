# Scope, triage and project status

This page explains what the project accepts, how maintainers handle issues and pull requests, and what the status labels mean. It doesn't promise response times, because DBA Garage is run by a small group of volunteers. You'll hear back when someone has time, and the labels show where things stand while you wait.

## What is in scope

DBA Garage collects scripts that help people who run SQL Server or PostgreSQL. A script fits when it is about one of these platforms, belongs to one of the topic folders (see the [file naming and layout guide](file-naming-and-layout.md) for the list), does a clear job that the header can describe, and can be reviewed and tested by someone else.

Scripts can be written in T-SQL, PostgreSQL SQL and PL/pgSQL, or PowerShell. Bash and Python are accepted when the job really needs them, for example a wrapper around a command line tool. Other languages aren't supported yet, because the checks can't read them.

The project is a poor fit for the following, and a maintainer will say so early.

- Other database platforms, such as MySQL, which was removed from the project. Open an issue if you think a platform should be added, and say who would review it.
- Scripts that are part of a paid product, or whose license is incompatible with MIT.
- Applications, frameworks and long automation projects. Small helper scripts are welcome, but a full monitoring system isn't.
- Scripts whose risk is larger than their benefit, or that can't be described honestly in a header.
- Help with a specific server problem. An issue tracker isn't a support desk, and the [report a problem](../.github/ISSUE_TEMPLATE/report-a-problem.yml) form is for problems with a script or a document in this repository.

## Issues

There are two forms. "Request a script" is for a script you'd like to see, and "Report a problem" is for a bug or a gap in a script or in the documentation. Blank issues are turned off so that each one arrives with the details a maintainer needs. Security problems aren't reported here. The [security policy](../SECURITY.md) explains the private route.

New issues start with the label "status: needs triage". A maintainer reads them, adds the platform label, and moves them on as described below. Please don't paste credentials, real server names or real data into an issue.

## Pull requests

A maintainer reads each pull request, and for a script they follow the [review and testing checklist](review-checklist.md). Reviewers may ask for changes, run the script on their own test instance, or decline it, and they explain why. Pull requests that change scripts need the automated checks to be green first, and risky changes need the extra approval described in the [automated checks guide](automated-checks.md).

## Status labels

Issues and pull requests move through a small set of stages. Labels show where an item is, and a maintainer sets them.

| Label | Meaning |
|---|---|
| status: needs triage | New and not read yet. |
| status: needs info | A maintainer asked a question, and the work is waiting on the reply. |
| status: ready | Agreed, in scope and free to pick up. Comment on it to claim it. |
| status: in progress | Someone is working on it. |
| status: in review | A pull request is open and waiting for review or changes. |
| status: needs owner decision | It needs a choice that only the project owner can make, such as scope, rights or a launch question. |
| status: blocked | It can't move until something else happens. The comments say what. |

Other labels add detail. The platform labels say whether it concerns SQL Server or PostgreSQL, "script request" marks a request for a new script, and "review: extra approval needed" is a note a maintainer can add to a pull request that needs a designated reviewer. It's only a note. What enforces the approval is the "Risky change approval" check, and adding or removing a label doesn't change it. The "good first issue" and "help wanted" labels mark good places to start.

An item is finished when the pull request is merged or the issue is closed, with a comment saying why when it was closed without a change.

## What to expect

Maintainers try to acknowledge new issues and pull requests, but there are no set times. An item that waits on you for a long time might be closed with a note, and you can reopen it whenever you're ready. If you see a problem with how an issue was handled, say so in the comments or raise it as a private conduct report as described in the [code of conduct](../CODE_OF_CONDUCT.md).
