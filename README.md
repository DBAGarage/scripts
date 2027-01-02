# DBA Garage scripts

Free SQL scripts for DBAs who run SQL Server or PostgreSQL, covering health checks, troubleshooting, performance, maintenance, security, backup, replication and more. Every script is reviewed and labeled read-only or makes changes. The scripts also feed the Scripts section of [dbagarage.com](https://dbagarage.com).

Browse the [SQL Server](sql-server/) or [PostgreSQL](postgres/) scripts, or read [CONTRIBUTING.md](CONTRIBUTING.md) to add one.

## Folder layout

Scripts are grouped by platform, then by topic, then by language. The topic and the language also become the script's tags on the website.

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

Inside each topic, a script goes in the folder for its language, for example `sql-server/always-on/t-sql/ag-health.sql`. A language folder is created with the first script in it.

| Platform | Language folders |
|---|---|
| sql-server | t-sql (.sql files), powershell (.ps1 files) |
| postgres | sql (.sql files), bash (.sh files), powershell (.ps1 files) |

The checker makes sure the language folder, the file extension and the Language line in the script's header agree.

[templates](templates/) holds a script template for each language, [docs](docs/README.md) holds the guides, and [tools](tools/) and [tests](tests/) hold the checker that reviews every pull request. The [naming guide](docs/file-naming-and-layout.md) explains how to name a script.

## Safety labels

| Label | What it means |
|---|---|
| Read-only | Only reads system views. It does not change data, settings or objects. |
| Makes changes | Can change data, settings or objects. It prints what it plans to do and waits for you to turn execution on. |

A read-only script can still use a lot of I/O or show sensitive details, so read the Risks line in the header. The [script safety rules](docs/script-safety-rules.md) explain how labels are chosen.

Read any script before you run it, and test it on a non-production server first. Its header lists the permissions it needs, the versions it was tested on and its dependencies.

## Contributing

1. Fork the repository and make a branch.
2. Copy the template for your language from [templates](templates/) into the right platform, topic and language folder.
3. Fill in the header.
4. Test on a non-production server, then run `python3 tools/check_scripts.py`.
5. Open a pull request and fill in the form.

A maintainer reads every script before it is merged, and a script that changes things needs approval from a designated reviewer too. The automated checks never run a script against a database. Keep passwords, keys, real server names and real data out of everything you submit (see [protecting secrets](docs/protecting-secrets.md)). The [how-to guide](docs/how-to-contribute.md) covers each step.

## Security and conduct

Report a vulnerability privately under the [security policy](SECURITY.md). Everyone is asked to follow the [code of conduct](CODE_OF_CONDUCT.md).

## License

MIT, see [LICENSE](LICENSE). Scripts are provided as-is, with no warranty. Contributions use the same license, and the [licensing guide](docs/licensing-and-attribution.md) explains how to credit work from elsewhere.
