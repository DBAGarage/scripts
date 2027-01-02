# Script safety rules

Scripts run on servers that matter, often in a hurry. These rules keep the safety label trustworthy and stop a script from surprising the person who runs it.

## The two labels

Every script has exactly one safety label in its header.

Read-only means the script only reads data and system views. It changes no data, settings, permissions or objects on the server. Temporary tables, table variables and temporary files that disappear when the script ends are fine.

Makes changes means the script can change data, settings, permissions, objects or the operating system, even rarely or only when an option is on. When in doubt, use this label, because a wrong Makes changes label costs a reviewer a few minutes and a wrong Read-only label can cost someone their data.

List what the script can change in Changes made, using the values in the [script header reference](script-header.md). A Read-only script lists None. The automated checks fail if the code changes something the list leaves out.

## Read-only does not mean harmless

Reading can still slow a busy server or expose sensitive data, so the header should cover three things.

- Load. Large system views, big table scans and physical checks can use a lot of I/O and hold locks. If yours can, say so in Risks, limit it to one database or object where possible, and say when to run it.
- Output. Query text, login names, host names, IP addresses and connection details end up in tickets and forums. Describe what can appear in Expected output and Risks, leave out what the job doesn't need, and never return password hashes or secrets.
- Permissions. Name the smallest permission that works in Required permissions, for example VIEW SERVER STATE or the pg_monitor role instead of sysadmin or superuser.

## Scripts that make changes

A script that changes something must be safe to run by accident, in every language.

1. Preview first. Print the command or the objects it would change, and change nothing until the person running it opts in with one switch that defaults to the safe choice: `@Execute bit = 0` in T-SQL, `\if :{?execute}` with a false default in psql (run it with `-v execute=true`, psql 13 or later), and `SupportsShouldProcess` in PowerShell so `-WhatIf` works. The [templates](../templates/) show each pattern.
2. Name the targets. Take the database, table or login as a parameter instead of acting on all of them, and list the targets in the preview. If acting on everything is the point, the preview says so.
3. Describe the effects. Risks says what changes, what locks it takes, and how to undo it or why you can't. Dropping an object, truncating a table, killing a session and VACUUM FULL can't be undone.
4. Keep the change small. Use a transaction when the platform allows it, change one object at a time, and stop at the first error. Note in Risks what a transaction doesn't cover.
5. Ask for only the permissions it needs, and never grant itself rights or switch off a security feature.

## What never belongs in a script

Send a script back if it contains any of these, however useful it is.

- Passwords, keys, tokens, connection strings with credentials, or real server, database or company names. Use placeholders such as myserver and mydatabase.
- Anything that sends data off the server, such as outside web addresses or file copies to shares, unless that is the script's purpose and the header says so.
- Operating system commands such as xp_cmdshell or COPY TO PROGRAM, unless the script can't work without them. They run with the rights of the database service, so they need extra approval.
- Anything that turns off or weakens a security setting, an audit or a backup, even temporarily.
- Real data, such as exports, query results and backups. Build sample data in the script with made-up values.

## When a script can't meet the standard

Some useful scripts, such as one that fails over a server or kills a runaway session, can't offer a preview or an undo. That is acceptable if the script says so. Label it Makes changes and state in the description, in Risks and in the pull request that there is no preview or no undo, and why. A designated reviewer must approve it, as for every script that changes things, and may ask for extra protection such as a required parameter that names the exact target. Maintainers can decline a script whose risk outweighs its benefit and will say why.

## How the rules are enforced

The automated checks compare the label and Changes made with the code, and they require a designated reviewer's approval when a script changes something. They can't judge whether a preview is honest or the risks are well written, so reviewers use the [review and testing checklist](review-checklist.md). The [automated checks guide](automated-checks.md) lists what the checks can and can't see.
