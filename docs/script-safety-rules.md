# Script safety rules

People run these scripts on servers that matter, often in a hurry and sometimes on production. The rules below exist so that the label on a script can be trusted and so that a script never surprises the person who runs it. Use this page when you decide which label to give a script, when you write a script that changes something, and when a reviewer is deciding whether a script is good enough to publish.

## The two labels

Every script carries exactly one of two safety labels in its header.

Read-only means the script reads data and system views and leaves everything as it found it. It does not change data, settings, permissions or objects in any database or on the server. Temporary tables, table variables and temporary files that disappear when the script ends are fine, because they don't touch anything the person running it cares about.

Makes changes means the script can change data, settings, permissions, objects or the operating system, even when it only does so in rare cases or only when an option is switched on. If you're unsure, use this label. Labeling a script as changing things when it doesn't costs a reviewer a few minutes, while the opposite costs someone their data.

Alongside the label, the Changes made field lists what the script can change, using the words in the [script header reference](script-header.md). A Read-only script lists None. A Makes changes script lists every kind of change it can make, and the automated checks fail if they find a change that the list leaves out.

## Read-only doesn't mean harmless

A script that only reads can still hurt a busy server or show things it shouldn't. The label says nothing about either, so the Risks field has to. Three things are worth checking before you call a script safe to run.

The first is load. Reading a large system view, scanning a big table or running a detailed physical check can use a lot of I/O and hold locks that make other sessions wait. If yours can do that, say so in Risks, limit it to one database or one object when you can, and say when it's best to run it. A heavy script is still welcome, and it just needs an honest warning.

The second is what shows up in the results. Query text, login names, host names, IP addresses, job steps and connection details can all appear in the output of a monitoring script, and someone may paste that output into a forum or a ticket. Say in Expected output and Risks what can appear, and leave out anything the job doesn't need. Never return password hashes or secrets.

The third is permissions. Ask for the smallest permission that works and name it in Required permissions, for example VIEW SERVER STATE or the pg_monitor role rather than sysadmin or superuser. A script that asks for more than it needs is harder to run safely, so a reviewer will ask why.

## Scripts that make changes

A script that changes something must be safe to run by accident. That is what the rules in this section are for, and they apply to any language.

It shows what it would do before it does it. The script prints the command or lists the objects it would change, and it does nothing else until the person running it asks for the change on purpose. Use one switch for this and make the safe choice the default. In T-SQL that's a variable such as `@Execute bit = 0`, in psql it's a variable that you turn on with `-v execute=true`, and in PowerShell it's `SupportsShouldProcess` so that `-WhatIf` works. The templates show each pattern.

It does one clearly named thing to clearly named objects. A script that acts on every database, every table or every login because nobody named one should have a parameter for the target and print the list of targets in the preview. If acting on everything is the point, the preview has to show that plainly.

It describes its effects and its limits. Usage says how to run it, Risks says what it changes, what locks it takes, and how to undo it or why it can't be undone. Rollback limits matter. Dropping an object, truncating a table, killing a session and running VACUUM FULL can't be undone, and the script should say that before anyone runs it.

It keeps the change small and reversible where it can. Use a transaction when the platform allows it, change one object at a time, and stop at the first error rather than pressing on. Write down in Risks anything that a transaction doesn't cover, like a DDL statement that commits on its own or a log backup chain that breaks.

It asks for what it needs and nothing more. The same least permissions rule applies here, and a script that changes things should never quietly grant itself rights or switch off a security feature.

## What never belongs in a script

Some things are a reason to send a script back, however useful it is, because the harm is hard to see from the outside.

- Passwords, keys, tokens, connection strings with credentials, and real server, database or company names. Use placeholders such as myserver and mydatabase.
- Anything that sends data off the server, such as calls to outside web addresses, linked servers you didn't name, or copying files to shares, unless that is the whole purpose of the script and the header says so.
- Operating system commands, such as xp_cmdshell or COPY TO PROGRAM, unless the script can't do its job without them. They are flagged for extra approval because they run with the rights of the database service.
- Switching off or weakening a security setting, an audit or a backup, even temporarily, as a side effect of something else.
- Real data. Exports, query results and backups don't belong in the repository. Build sample data inside the script with made up values.

## When a script can't meet the standard

Some useful scripts can't offer a preview, or can't be undone. Failing over a server, killing a runaway session and clearing a queue are examples. That's acceptable, and the rule is to be honest about it instead of pretending the script is risk free.

Label it Makes changes, list what it changes, and write in the description and in Risks that no preview is possible or that the change can't be reversed, and say why. Explain the same thing in the pull request, so that the reviewer knows it was a choice and not an oversight. A designated reviewer has to approve it, as they do for every script that changes things, and they may ask for extra protection such as a required parameter naming the exact target. Maintainers can decline a script whose risk is larger than its benefit, and they'll say why.

## How the rules are enforced

The automated checks catch the mistakes a computer can find. They compare the label and the Changes made list with what the code contains, and they ask for an approval from a designated reviewer when a script changes something. They can't judge whether a preview is honest or whether the risks are written well, so those parts are in the [review and testing checklist](review-checklist.md) that a reviewer follows. The [automated checks guide](automated-checks.md) explains what the checks can and can't see.
