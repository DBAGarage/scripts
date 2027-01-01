# Contributing

Contributions, script requests, and problem reports are welcome. This page is the short version, and the full walkthrough is in the [how-to guide](docs/how-to-contribute.md). All of the guides are listed in the [docs index](docs/README.md). The [wiki](https://github.com/DBAGarage/scripts/wiki) only points back to them, so the repository stays the one place the rules are kept.

## Contributing a script

1. Choose the database and topic folder that best fits your script. The [naming and layout guide](docs/file-naming-and-layout.md) shows where it goes and what to call it.
2. Copy the template for your language from the [templates](templates/) folder into that folder, and fill in every header field. The [script header reference](docs/script-header.md) explains each one, including what to write for the contact, the supported and tested versions, what the script changes, and its dependencies. Bash and Python scripts use the same fields in `#` comments.
3. Label the script Read-only if it only reads data, or Makes changes if it can change data, schema, configuration, or other state. The [script safety rules](docs/script-safety-rules.md) describe how to choose, and what a script that changes things must do, such as showing a preview first. Describe the permissions, risks and any impact even for read-only scripts.
4. Test in a non-production environment on the versions you list, and follow the [review and testing checklist](docs/review-checklist.md). Include usage and expected output in the header without sensitive data. If you can't test a version, say so and don't claim it.
5. Run `python3 tools/check_scripts.py`, or `py tools\check_scripts.py` on Windows, to see what the automated checks will report. The [automated checks guide](docs/automated-checks.md) explains them, including the extra approval that scripts which change things need.
6. Open a pull request and fill in the form. It asks for the same details as the header, plus your test results and a confirmation that you have the right to share the script under the MIT license.

## Requesting a script or reporting a problem

Use the issue forms. "Request a script" is for a script you'd like to see, and "Report a problem" is for a bug or a gap in a script or in the documentation. What fits the project is described in the [scope and triage guide](docs/triage-and-labels.md), which also lists the status labels.

## Keeping secrets out

Do not include credentials, private data, or sensitive server details in contributions or reports. Use placeholders such as myserver and mydatabase, and don't commit exports, backups or key files. Installing the pre-commit hooks catches most mistakes before they leave your computer, and the [guide to protecting secrets](docs/protecting-secrets.md) says what to do if something slips through. The contact in a header is public and permanent, so use a GitHub handle or a GitHub noreply address if you prefer.

## Licensing

Contributions are accepted under the [MIT license](LICENSE), which also covers the rest of the repository. Only submit work you wrote or have the right to share, and credit anything adapted from somewhere else. The [licensing guide](docs/licensing-and-attribution.md) explains how.

## Security and conduct

Report vulnerabilities privately as described in the [security policy](SECURITY.md). Everyone is expected to follow the [code of conduct](CODE_OF_CONDUCT.md).

Review scripts and their risks before running them, especially in production.
