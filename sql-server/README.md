# SQL Server

Scripts for SQL Server DBAs, grouped by topic. Each header says whether the script only reads or makes changes, the versions it supports and what it needs.

| Folder | What is in it |
|---|---|
| [always-on](always-on/) | Availability groups, listeners, replica health, failover and readiness checks. |
| [backup](backup/) | Backup history, restore checks and anything about recoverability. |
| [cdc](cdc/) | Setting up and checking change data capture, its capture jobs, latency and cleanup. |
| [health-checks](health-checks/) | Read-only checks that say whether an instance or a database is in good shape, such as capacity, jobs, configuration and errors. |
| [maintenance](maintenance/) | Index and statistics work, vacuuming, integrity checks, cleanup and housekeeping jobs. |
| [performance](performance/) | Waits, slow queries, missing and unused indexes, and plans. |
| [replication](replication/) | Setting up and checking replication, and finding out why it is behind. |
| [security](security/) | Logins, roles, permissions, auditing and encryption checks. |
| [troubleshooting](troubleshooting/) | Scripts to run when something is already wrong, such as blocking, long running sessions, failed jobs and errors. |

Inside each topic, scripts go in a folder for their language, which is t-sql for .sql files and powershell for .ps1 files. For example, sql-server/always-on/t-sql/ holds the T-SQL scripts for Always On. The checker makes sure the folder, the file extension and the Language line in the header agree.

To add a script, read the [how-to guide](../docs/how-to-contribute.md).
