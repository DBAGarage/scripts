# How to contribute a script

This guide takes you from choosing a script to a merged pull request, and you don't need open source experience. If a step is unclear or wrong, open an issue. Each rule is explained in one guide that this page links to: the [script header reference](script-header.md), the [script safety rules](script-safety-rules.md), the [review and testing checklist](review-checklist.md) and the [automated checks](automated-checks.md).

## Step 1, choose what to work on

Browse the open issues labeled "script request". "status: ready" means the script is agreed and free to take, and "good first issue" marks the easier ones. Comment on the one you want, and a maintainer will set it to "status: in progress".

If you already have a script, open a "Request a script" issue first so a maintainer can tell you early whether it fits. The [scope and triage guide](triage-and-labels.md) explains what fits.

## Step 2, fork and clone the repository

Fork the repository on GitHub, then clone your fork.

```bash
git clone https://github.com/<your-username>/scripts.git
cd scripts
```

## Step 3, make a branch

Use one branch per script so a reviewer reads one change at a time.

```bash
git switch -c add-blocking-sessions
```

## Step 4, pick the folder

A script goes in a platform folder (`sql-server` or `postgres`), then one topic folder, then the folder for its language. The topic decides where the script appears on the website, so pick the one it is mostly about.

| Folder | What belongs there |
|---|---|
| always-on | Availability groups, listeners, replica health, failover and readiness checks. |
| backup | Backup history, restore checks and anything about recoverability. |
| cdc | Setting up and checking change data capture, its capture jobs, latency and cleanup. |
| health-checks | Read-only checks that say whether an instance or a database is in good shape, such as capacity, jobs, configuration and errors. |
| maintenance | Index and statistics work, vacuuming, integrity checks, cleanup and housekeeping jobs. |
| performance | Waits, slow queries, missing and unused indexes, and plans. |
| replication | Setting up and checking replication, and finding out why it is behind. |
| security | Logins, roles, permissions, auditing and encryption checks. |
| troubleshooting | Scripts to run when something is already wrong, such as blocking, long running sessions, failed jobs and errors. |

The always-on and cdc folders exist only for SQL Server. If a script is about one feature, use that feature's folder. If two folders fit, pick the one a DBA would open first, since the website searches names and summaries too.

Inside the topic, use the folder for your script's language. Create it if it isn't there yet.

| Platform | Language folders |
|---|---|
| sql-server | t-sql for .sql files, powershell for .ps1 files |
| postgres | sql for .sql files, bash for .sh files, powershell for .ps1 files |

The checker makes sure the folder, the file extension and the Language line in your header agree, and the website shows the topic and the language as tags. Name the file with lowercase words joined by hyphens, like `blocking-sessions.sql` (see the [file naming and layout guide](file-naming-and-layout.md)).

## Step 5, start from a template

Copy the template for your language (T-SQL, PostgreSQL or PowerShell) from `templates` into the right folder under its final name.

```bash
mkdir -p sql-server/troubleshooting/t-sql
cp templates/tsql-script.sql sql-server/troubleshooting/t-sql/blocking-sessions.sql
```

PostgreSQL scripts can also be Bash, with the same header fields in `#` comment lines. Another language, such as Python, needs a new language folder first, so open an issue before you write it.

## Step 6, fill in the header

Fill in every header field so a reader can judge whether the script is safe to run without reading the code. The [script header reference](script-header.md) explains each field.

Choose the safety label first. Use Read-only if the script only reads. Use Makes changes if it can change anything, including settings, permissions or data, then list what it changes and have it print a preview before it acts. The [script safety rules](script-safety-rules.md) explain how, and why a read-only script can still need a warning in Risks.

Your contact is public and permanent once committed. If you prefer not to publish an email, use a GitHub handle or your GitHub noreply address (in your GitHub email settings).

## Step 7, test it and run the checks

Run the script on a non-production instance, on each version under "Tested on". The [review and testing checklist](review-checklist.md) shows how to start a throwaway SQL Server or PostgreSQL container. If you can't test a version, say so in the header and the pull request. "Not tested" is always acceptable, and claiming a test you didn't run is the one thing that gets a script rejected.

Then run the checks the pull request runs.

```bash
python3 tools/check_scripts.py
```

On Windows use `py tools\check_scripts.py`. `make check` does the same. The checker names the file, the line and the fix, and needs only Python.

Install the pre-commit hooks once to run the checks and a secret scan on each commit.

```bash
pip install pre-commit
pre-commit install
```

The [guide to protecting secrets](protecting-secrets.md) covers what to keep out of a script and what to do if something slips in.

## Step 8, commit and open a pull request

Commit with a short message that says what the script does, push and open a pull request. The form asks for your header details and test results, so copy them across. It also asks you to confirm you have the right to share the script under the MIT license (see the [licensing guide](licensing-and-attribution.md)).

## Step 9, checks and feedback

Two checks run on every pull request. Neither connects to a database or runs your script.

- "Check scripts" tests the header, file name, folder, encoding and anything that looks like a secret. Each failure names a file, a line and a fix. A file saved as UTF-16 (SSMS does this with some save options) fails because the checker won't guess, so save it again as UTF-8.
- "Risky change approval" flags scripts that change things or that the checker can't read or scan. A designated reviewer must approve the latest commit, and the check shows as failed until then. The reviewer re-runs it after approving. The [automated checks guide](automated-checks.md) lists what is flagged, including false alarms.

A maintainer may ask for changes. Push more commits to the same branch and the pull request updates. New commits re-run the checks and set earlier approvals aside, because a reviewer approved the version they read.

## Step 10, after it's merged

Your script appears in the repository, and on the Scripts page once the website updates. If you find a problem later, open a "Report a problem" issue or send a fix the same way.

## Project status

Issues and pull requests carry status labels. The [scope and triage guide](triage-and-labels.md) lists them.
