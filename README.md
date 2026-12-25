# DBA Garage scripts

Free SQL scripts for database professionals. Health checks, troubleshooting, performance, maintenance, monitoring, security and backup scripts for SQL Server, PostgreSQL and MySQL. Every script is reviewed and labeled read-only or makes changes. These scripts power the Scripts section of [dbagarage.com](https://dbagarage.com).


Browse scripts by database: [SQL Server](sqlserver/), [PostgreSQL](postgres/), or [MySQL](mysql/). See [CONTRIBUTING.md](CONTRIBUTING.md) to contribute.


## Platforms

- SQL Server
- PostgreSQL
- MySQL

## Folder layout

Scripts are grouped by platform, then by task.

```text
sqlserver/
  backup/
  maintenance/
  monitoring/
  performance/
  security/
postgres/
  (same task folders)
mysql/
  (same task folders)
```

## Safety labels

| Label | What it means |
|---|---|
| Read-only | Only reads system views. It does not change data, settings or objects. |
| Makes changes | Can change data, settings or objects. It prints what it plans to do and waits for you to turn execution on. |

## Before you run anything

Read the script first. Run it on a test server before production. Check the header for the permissions it needs.

## Contributing

1. Fork the repository.
2. Add your script to the right platform and task folder.
3. Fill in the header: name, description, supported versions, permissions and safety label.
4. Open a pull request.

A maintainer reads every script and runs it on a test server before it is merged.

## License

MIT. See [LICENSE](LICENSE). Scripts are provided as-is, with no warranty.
