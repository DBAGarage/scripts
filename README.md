# DBA Garage scripts

Free SQL scripts for database professionals. Health checks, troubleshooting, performance, maintenance, security, backup, replication and more for SQL Server and PostgreSQL. Every script is reviewed and labeled read-only or makes changes. These scripts power the Scripts section of [dbagarage.com](https://dbagarage.com).

Browse scripts by database: [SQL Server](sql-server/) or [PostgreSQL](postgres/). To contribute, start with the [how-to guide](docs/how-to-contribute.md) or the shorter [CONTRIBUTING.md](CONTRIBUTING.md). The [wiki](https://github.com/DBAGarage/scripts/wiki) has a short map that points to the same guides.

## Platforms and languages

Scripts are for SQL Server and PostgreSQL. They can be written in T-SQL, PostgreSQL SQL and PL/pgSQL, or PowerShell, and Bash or Python when a job needs them. Each script says which language it uses, and which modules, features or extensions it depends on, in its header.

## Folder layout

Scripts are grouped by platform, then by topic. The folders are named for the feature or the job a script is about, so a DBA who wants the change data capture scripts, or the ones to run when something is broken, can go straight to them.

```text
sql-server/
  always-on/
  backup/
  cdc/
  health-checks/
  maintenance/
  performance/
  replication/
  security/
  troubleshooting/
postgres/
  backup/
  health-checks/
  maintenance/
  performance/
  replication/
  security/
  troubleshooting/
```

The language isn't a folder. It's in the script's header and its file extension, and the website shows it as a tag, so a T-SQL and a PowerShell script on the same topic sit side by side.

The other folders hold what the project needs to run. The [templates](templates/) folder has a script template for each language, [docs](docs/README.md) has the guides, and [tools](tools/) and [tests](tests/) hold the checker that reviews every pull request. The [naming guide](docs/file-naming-and-layout.md) explains how to name a script.

## Safety labels

| Label | What it means |
|---|---|
| Read-only | Only reads system views. It does not change data, settings or objects. |
| Makes changes | Can change data, settings or objects. It prints what it plans to do and waits for you to turn execution on. |

A read-only script can still use a lot of I/O or show sensitive details, so read the Risks line in the header too. The [script safety rules](docs/script-safety-rules.md) explain how the labels are chosen and what a script that makes changes has to do.

## Before you run anything

Read the script first. Run it on a test server before production. Check the header for the permissions it needs, the versions it was tested on and what it depends on. A script is only described as tested on the versions its header names.

## Contributing

1. Fork the repository.
2. Copy the template for your language from the [templates](templates/) folder into the right platform and topic folder.
3. Fill in the header, which covers what the script does, the versions it supports and was tested on, what it changes, the permissions and dependencies it needs, and who to contact.
4. Run `python3 tools/check_scripts.py` to see what the pull request checks will say.
5. Open a pull request and fill in the form.

A maintainer reads every script before it is merged, and scripts that change things need a second approval. Scripts are never run against a real database by the automated checks. Please keep passwords, keys, real server names and real data out of everything you submit. The [guide to protecting secrets](docs/protecting-secrets.md) shows how.

## Security and conduct

Report a vulnerability privately, as described in the [security policy](SECURITY.md). Everyone taking part is asked to follow the [code of conduct](CODE_OF_CONDUCT.md).

## License

MIT. See [LICENSE](LICENSE). Scripts are provided as-is, with no warranty. Contributions are accepted under the same license, and the [licensing guide](docs/licensing-and-attribution.md) explains how to credit work that came from somewhere else.
