# Contributing

You can contribute a script, request one or report a problem. The [how-to guide](docs/how-to-contribute.md) has every step, and the [docs index](docs/README.md) lists the other guides. The [wiki](https://github.com/DBAGarage/scripts/wiki) only points back to them.

## Contributing a script

1. Fork the repository and make a branch.
2. Copy the template for your language from [templates](templates/) into the right platform and topic folder. The [naming and layout guide](docs/file-naming-and-layout.md) shows where a script goes.
3. Fill in every header field, following the [header reference](docs/script-header.md), and label the script Read-only or Makes changes under the [safety rules](docs/script-safety-rules.md). Bash and Python scripts use the same fields in `#` comments.
4. Test on a non-production server, on each version you list, using the [testing checklist](docs/review-checklist.md). If you can't test a version, say so and don't claim it. Then run `python3 tools/check_scripts.py` (`py tools\check_scripts.py` on Windows). A script that changes things also needs an extra approval, explained in the [automated checks guide](docs/automated-checks.md).
5. Open a pull request and fill in the form. It asks for your header details, your test results and a confirmation that you can share the script under the MIT license.

## Requesting a script or reporting a problem

Use the issue forms. "Request a script" is for a script you want, and "Report a problem" is for a bug or gap in a script or the documentation. The [scope and triage guide](docs/triage-and-labels.md) says what fits.

## Keeping secrets out

Never include credentials, private data or real server details in a contribution or report. Use placeholders such as myserver and mydatabase, and don't commit exports, backups or key files. The pre-commit hooks catch most mistakes, and the [guide to protecting secrets](docs/protecting-secrets.md) covers what to do if one slips through. A header contact is public and permanent, so a GitHub handle or noreply address works.

## Licensing

Contributions are accepted under the [MIT license](LICENSE). Submit only work you wrote or may share, and credit adapted code as the [licensing guide](docs/licensing-and-attribution.md) explains.

## Security and conduct

Report vulnerabilities privately under the [security policy](SECURITY.md). Everyone is expected to follow the [code of conduct](CODE_OF_CONDUCT.md).

