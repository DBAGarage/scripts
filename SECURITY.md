# Security policy

DBA Garage shares scripts that people run on real servers, so a security problem here can reach further than the repository itself. Please tell us about problems privately first, so that they can be fixed before they are widely known.

## How to report a problem

Use GitHub's private vulnerability reporting. Open the [report form](https://github.com/DBAGarage/scripts/security/advisories/new), describe what you found, and submit it. Only the maintainers can see the report, and you can talk it through with them there.

If you can't use that form, for example because you don't have a GitHub account, open a normal issue that says you need a private way to report a security problem, and leave out every detail of the problem itself. A maintainer will arrange something else with you.

Please don't open a public issue or pull request, or post in a discussion, with the details of a vulnerability.

## What to report

Please report anything that could harm someone who runs a script or who uses the repository, such as these.

- A script that can be made to run something its author didn't intend, for example through dynamic SQL built from input without proper quoting.
- A script that exposes sensitive information that its header doesn't warn about, or that sends data somewhere it shouldn't.
- A script that does something destructive that its safety label and header don't say.
- A weakness in the workflows, the checker or the review process that could let unreviewed or harmful code into the main branch, or that could expose a secret.
- A secret, credential or private detail that has been committed to the repository, its issues or its pull requests. Report it privately, and don't include the value.

A script that simply has a bug, or that doesn't work on some version, isn't a security problem. Please report those with the "Report a problem" form.

## What to include

Tell us which file or workflow is affected, what you did, what happened, and what you think the impact is. If you can, say which platform and version you used. Please don't include real credentials, real data or anyone's private information. If the report is about a leaked secret, describe where it is without pasting it.

## What to expect

The maintainers are volunteers and can't promise how fast they'll answer, but they'll read every report. They will confirm whether they agree it's a problem, fix it or remove the affected script, and credit you in the fix if you'd like that. Please give them a reasonable time to fix a problem before you talk about it publicly, and tell them if you plan to.

If a secret was exposed, rotate or revoke it straight away without waiting for a reply. The [guide to protecting secrets](docs/protecting-secrets.md) explains why that has to come first.

## Supported versions

Only the current contents of the main branch are maintained. A fix goes into the main branch, and there are no older releases to patch.

## Running scripts safely

Nothing here replaces reading a script before you run it. Read the header, check the permissions it asks for, and run it on a test server first. The [script safety rules](docs/script-safety-rules.md) describe what every script is expected to do.
