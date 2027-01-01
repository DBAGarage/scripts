# How to contribute a script

This guide walks you from picking something to work on to seeing your pull request merged. You don't need to have contributed to open source before. If a step here is unclear or wrong, please open an issue, because the next person will hit the same snag.

Every rule in this guide has one home, and this page links to it rather than repeating it. That way the rules can't drift apart. The pages you'll use most are the [script header reference](script-header.md), the [script safety rules](script-safety-rules.md), the [review and testing checklist](review-checklist.md) and the [automated checks](automated-checks.md).

## Step 1, choose what to work on

Look through the open issues that carry the "script request" label. Issues marked "status: ready" are agreed, in scope and waiting for someone to pick them up, and "good first issue" marks the gentler ones. Leave a comment on the one you want so two people don't write the same script. A maintainer will set it to "status: in progress".

If you already have a script you'd like to share, open a request first using the "Request a script" form. It takes a few minutes and lets a maintainer tell you early whether the script fits the project, which saves you from polishing something that can't be accepted. The [scope and triage guide](triage-and-labels.md) explains what fits.

## Step 2, fork and clone the repository

Fork the repository on GitHub, then clone your fork.

```bash
git clone https://github.com/<your-username>/scripts.git
cd scripts
```

Working in a fork keeps your experiments away from the main repository, and it's how outside contributors work.

## Step 3, make a branch

Make one branch per script so that a reviewer can read one change at a time.

```bash
git switch -c add-blocking-sessions
```

## Step 4, pick the folder

Scripts live in two levels, the platform and then the task. The platform is `sqlserver` or `postgres`, and the task is one of the folders below. The folder decides where the script appears on the website, so choose the task the script is mostly about.

| Folder | What belongs there |
|---|---|
| backup | Backup history, restore checks, and anything about recoverability |
| maintenance | Index, statistics and vacuum work, cleanup, and housekeeping jobs |
| monitoring | Current activity, job and replication health, capacity and trends |
| performance | Blocking, waits, slow queries, missing indexes and plans |
| security | Logins, roles, permissions, auditing and encryption checks |

Each script goes directly in one of these folders, with no extra subfolders. The [file naming and layout guide](file-naming-and-layout.md) covers the name. In short, use lowercase words joined with hyphens, like `blocking-sessions.sql`.

## Step 5, start from a template

Copy the template for your language into the right folder under its final name. The templates are in the `templates` folder, and there is one each for T-SQL, PostgreSQL and PowerShell.

```bash
cp templates/tsql-script.sql sqlserver/performance/blocking-sessions.sql
```

Scripts in Bash or Python are accepted when a task really needs them. Use the same header fields in `#` comment lines, as described in the [script header reference](script-header.md).

## Step 6, fill in the header

Every field in the header is needed. The reference explains what each one is for, and the short version is that a reader should be able to decide whether it's safe to run a script on their server without reading the code first. The fields cover what the script does, the versions it supports and the versions you tested, what it changes, what permissions it needs, what it depends on, and who to contact.

Decide on the safety label carefully, because it's the first thing people look at. If the script only reads, use Read-only. If it can change anything, including settings, permissions or data, use Makes changes, list what it changes, and make it print a preview before doing anything. The [script safety rules](script-safety-rules.md) show how, and why a read-only script can still need a warning in its Risks field.

Your contact is public and permanent once it's committed. Use a GitHub handle or your GitHub noreply address if you'd rather not publish a personal email. You can find the noreply address in your GitHub email settings.

## Step 7, test it and run the checks

Run the script on a non-production instance, on each version you list under "Tested on". The [review and testing checklist](review-checklist.md) shows how to start a throwaway SQL Server or PostgreSQL container in a couple of minutes. If you can't test a version, say so in the header and the pull request. Saying "Not tested" is always fine and saying you tested something you didn't is the one thing that will get a script rejected.

Then run the same checks that the pull request will run.

```bash
python3 tools/check_scripts.py
```

On Windows use `py tools\check_scripts.py`. If you have make, `make check` does the same. The checker tells you the file, the line and what to change. It needs nothing installed beyond Python.

It helps to install the pre-commit hooks once, so the checks and a secret scan run every time you commit.

```bash
pip install pre-commit
pre-commit install
```

The [guide to protecting secrets](protecting-secrets.md) explains what to keep out of a script and what to do if something slips in.

## Step 8, commit and open a pull request

Commit your script with a short message that says what it does, and push your branch. Then open a pull request. The pull request form asks for the same things the header holds, plus the test results, so copy the details across rather than retyping them. It also asks you to confirm that you wrote the script or have the right to share it under the MIT license, which the [licensing guide](licensing-and-attribution.md) explains.

## Step 9, checks and feedback

Two checks run on every pull request, and neither one touches a database or runs your script.

The "Check scripts" check tests the header, the file name, the folder, the file encoding and whether anything looks like a secret. If it fails, open the run and read the list. Each line names a file, a line number and what to fix. One failure worth knowing about is a file saved as UTF-16, which is what SSMS does with some save options. The checker refuses to guess, so save the file again as UTF-8 and push.

The "Risky change approval" check looks for scripts that change things or that the checker can't fully read. If your script is flagged, a designated reviewer has to approve the latest commit before it can be merged, and the check will show as failed until they have. That isn't a judgment on you. It's a second pair of eyes on anything that could change someone's data, and the reviewer re-runs the check after approving. The [automated checks guide](automated-checks.md) explains exactly what is flagged and why, including the false alarms you might see.

A maintainer will read your script and may ask for changes. Push more commits to the same branch to answer them, and the pull request updates itself. New commits re-run the checks and set earlier approvals aside, because a reviewer approved the version they read and not the one you changed afterwards.

## Step 10, after it's merged

Once your script is merged it shows up in the repository and, after the website is updated, on the Scripts page. If you find a problem with your script later, open a "Report a problem" issue or send a fix the same way.

## Project status

Issues and pull requests move through the same few stages, and each stage has a label. The [scope and triage guide](triage-and-labels.md) lists them and says what each one means.
