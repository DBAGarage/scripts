# Security policy

Please report security problems privately, because people run these scripts on real servers and a fix should come before the details are widely known.

## How to report

Use GitHub's private vulnerability reporting. Open the [report form](https://github.com/DBAGarage/scripts/security/advisories/new) (the repository's Security tab, then "Report a vulnerability"), describe the problem and submit it. Only people with admin access to the repository can see it. The maintainers, amyabelsql and jakeabel, respond.

If you can't use the form, for example because you don't have a GitHub account, open an issue that says you need a private way to report a security problem, with no details. A maintainer will arrange another way.

Never post vulnerability details in a public issue, pull request or discussion.

## What to report

Report anything that could harm someone who runs a script or uses the repository, such as:

- A script that can be made to run unintended code, for example dynamic SQL built from input without proper quoting.
- A script that exposes sensitive information its header doesn't warn about, or sends data somewhere it shouldn't.
- A destructive action that the safety label and header don't state.
- A weakness in the workflows, checker or review process that could let harmful code reach the main branch or expose a secret.
- A secret or private detail committed to the repository, an issue or a pull request. Leave out the value.

A bug, or a script that fails on some version, isn't a security problem. Use the "Report a problem" form for those.

## What to include

Say which file or workflow is affected, what you did, what happened and the impact you see, plus the platform and version if you can. Leave out real credentials and data. For a leaked secret, say where it is without pasting it.

## What to expect

The maintainers are volunteers and can't promise a response time, but they read every report. They will confirm whether it is a problem, fix it or remove the affected script, and credit you if you want. Please allow reasonable time for a fix before you discuss it publicly, and tell them if you plan to.

If a secret was exposed, rotate or revoke it straight away without waiting for a reply. See [protecting secrets](docs/protecting-secrets.md).

## Supported versions

Only the current main branch is maintained, and there are no older releases to patch.

## Running scripts safely

Read a script and try it on a test server before you use it on a real one. The [script safety rules](docs/script-safety-rules.md) say what every script should do.
