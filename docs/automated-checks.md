# Automated checks

Two checks run on every pull request and on every push to the main branch. Both are small Python programs that read the files, so they need nothing installed beyond Python 3.9 or newer. They never connect to a database and they never run a submitted script, which is what makes them safe to run on a pull request from a stranger.

This page explains what they check, what they can't see, and how the extra approval for risky changes works. If a check fails on your pull request, the [how-to guide](how-to-contribute.md) has the short version of what to do, and this page has the detail.

## Running the checks yourself

Run the checks before you push. They are the same ones that run in the pull request, so if they pass locally they will pass there.

```bash
python3 tools/check_scripts.py
```

On Windows, use the Python launcher.

```powershell
py tools\check_scripts.py
```

If you have make, `make check` runs the same command, `make check-changed` looks only at files that changed compared with origin/main, and `make test` runs the unit tests for the checker. `python3 tools/catalog.py` lists the scripts it finds. The pre-commit hooks run the checker on every commit once you've installed them, as described in the [guide to protecting secrets](protecting-secrets.md).

The exit code is 1 when something must be fixed, and 0 otherwise. Files that need a reviewer's attention are reported but don't make the check fail, because a script that changes things is allowed, as long as someone has looked at it.

## The "Check scripts" check

It fails the pull request when any of these are true, and it names the file, the line and the problem each time.

- A script has no header, or a field is missing, empty, still a placeholder, or invalid. The [script header reference](script-header.md) describes each field.
- A script is in the wrong folder or its name breaks the [naming convention](file-naming-and-layout.md).
- Two paths in the repository match apart from capital letters, for example docs/Guide.md and docs/guide.md, which can't both exist in a clone on Windows or macOS.
- A Read-only script contains something that changes state, or a Makes changes script changes something that the Changes made field doesn't list.
- The license of adapted code is missing or can't be used here.
- A file can't be read as UTF-8 text. That includes files saved as UTF-16 (which SSMS does with some save options), files with invalid UTF-8, binary files, files over 2 MB, and symbolic links. The check fails on purpose here, because a file that can't be read can't be checked, and passing it silently would make the check meaningless. Save the file again as UTF-8 and push.
- A forbidden file type is present, such as an environment file, a key or certificate, a PostgreSQL password file, a connection string file, a backup, a database file or a data export.
- Something looks like a secret, such as a private key, a known token format, a password inside a connection string or a URL, or a password assigned to a literal value. The message gives the rule, the file and the line. It never prints the value, so the log can't leak it.

The check also reports warnings, which don't fail the build, for things like internal IP addresses, network share paths and internal host names, since those are often real names that should be replaced with placeholders.

Email addresses are never treated as secrets, so contact addresses in headers pass.

The Git history of the pull request is also scanned with gitleaks, which looks for known token formats and high entropy strings in every commit. This matters because a secret that was added and removed within the same pull request is still in the history, and it is still exposed. The scan runs even when the file check fails, so one run lists every problem, and it shows the rule, the file, the line and the commit with the value hidden.

## Finding risky operations

Every script is scanned for operations that can change things, whether or not the header says so. The scan covers all of the file and not only the lines that were added, because a small edit can change how old lines behave.

It looks for inserts, updates, deletes and merges, creating, altering and dropping objects, truncating tables, permission changes, configuration changes, maintenance commands such as VACUUM, REINDEX and DBCC, operating system commands, dynamic SQL, running procedures or anonymous blocks, and access to files or outside addresses. The exact list matches the values of the Changes made field.

What it does with your code depends on the language.

| Language | How it reads the file | What it can't see |
|---|---|---|
| T-SQL | Reads keywords from code. Ignores comments, strings and quoted names, handles mixed case and statements that span lines, and knows that temporary tables and table variables are scratch space. | Code built at run time, procedures stored elsewhere, and anything in other files. SQLCMD and similar client commands are noted. |
| PostgreSQL SQL and PL/pgSQL | Reads keywords from code, including inside dollar-quoted function and DO bodies. Ignores comments, strings and quoted names. psql commands such as \copy, \i and \gexec are noted. | The same limits as T-SQL, and statements that another session or a function the script calls would run. |
| PowerShell | Matches commands and SQL text by pattern. It isn't parsed. | Code built at run time, aliases, splatting, and anything in other modules. |
| Bash and Python | Matches commands and SQL text by pattern. They aren't parsed. | Code built at run time, and anything in other files or packages. |

A statement that is written inside a string, such as `'DELETE FROM t'`, is reported as possible dynamic SQL, because scripts often build commands that way. Plain text that only mentions a word, like 'Update complete', is ignored.

### False positives and limits

A keyword scan is a tool for pointing a reviewer at the right lines. It isn't proof that a script is safe, and a clean result doesn't mean a script is harmless. It will sometimes flag something that is fine. Comments and ordinary strings are handled, but a word in an unusual place, a name that looks like a keyword, or a statement kept in a string for a good reason can still be reported.

There is deliberately no comment or setting that turns a finding off. If a contributor could silence the check from inside their own script, the check would protect nobody. When a finding is a false alarm, say so in the pull request and let a designated reviewer decide. That takes a minute and it keeps the gate honest.

The checks can't judge whether a preview is honest, whether the risks are described well, or whether a script is a good idea. Those parts stay with the reviewer and follow the [review and testing checklist](review-checklist.md).

## The "Risky change approval" check

Some changes need a second person to look at them before they can be merged. The "Risky change approval" check decides whether a pull request is one of them, and whether it has that approval.

A pull request needs extra approval when any script in it is flagged. A script is flagged when the scan found a risky operation, when the header says Makes changes, or when the checker couldn't read or scan the file or its header was invalid. Pull requests that change only documentation, or only add read-only scripts with no findings, pass the check straight away.

For a flagged pull request the check passes only when a designated reviewer has approved the latest commit, and no designated reviewer is asking for changes. The rules it applies are these.

- Only an approving review counts. A comment doesn't, and a label or a checkbox in the pull request can't satisfy the check, because the author controls those.
- The approval has to be on the current head commit. If the author pushes again, earlier approvals stop counting and the reviewer needs to look at the new version. The check runs again on every new commit.
- The check doesn't start by itself when a review is submitted, so after a designated reviewer approves, the reviewer (or the maintainer merging) re-runs it, as described in the next section.
- The pull request author can't approve their own pull request, even if they are on the designated list.
- A later review from the same person replaces their earlier one, so a dismissed approval or a newer request for changes is respected.
- If the check can't complete, for example because the list of designated reviewers is missing, it fails. It never passes because it was unable to decide.

### After you approve, re-run the check

A flagged pull request shows the "Risky change approval" check as failed until a designated reviewer has approved, so it's red when it's opened, and that's expected. After the approval, open the failed check, choose "Re-run failed jobs", and it reads the new review and passes. Anyone with write access can do this.

The check doesn't restart on its own when a review is submitted, and that was tried and dropped on purpose. In a test pull request, an approval from a second reviewer started a second run that passed, but the earlier failed run stayed on the same commit and the pull request stayed blocked until that first run was re-run. GitHub keeps every run of a check, and a failed one blocks the merge even when a later one passes. Starting a run on each review would only have left more failed runs to clear, and re-running the one run on the commit is simpler. The same test showed the other half of the rule, which is that an approval is set aside when a new commit is pushed and the check fails again until the reviewer approves the new commit.

### Who can approve

The designated reviewers are the GitHub usernames listed in the file .github/designated-reviewers.txt. The check reads that file from the base branch and not from the pull request, so a pull request can't add its own author to the list. Changing the list is itself a change to the automation, which needs the code owner review described below.

A few limits are worth knowing about.

- The list holds individual usernames. Teams aren't supported, because the read-only token that the check runs with can't list team members.
- Everyone on the list should have write access to the repository, so that their review counts for branch protection as well.
- There are two designated reviewers, amyabelsql and jakeabel, and each can approve the other's risky changes. Nobody can approve their own pull request, so a flagged change from either of them needs the other one. If only one of them is available, the repository administrator bypass in the branch ruleset is the way out, which is an explicit choice that should be explained in the pull request.
- Approval from the designated reviewers is enforced through a required status check in the branch ruleset. The [repository settings guide](repository-settings.md) lists what is applied and what depends on the plan or on the repository being public.

### Pull requests from forks

Both workflows use the pull_request trigger, with read-only permissions, and they don't use any secret. A pull request from a fork runs with a read-only token, so it can read the reviews and nothing else, and it can't change the repository. The workflows never use pull_request_target, which would give code from a stranger a token with write access.

The workflow files and the checker come from the pull request, so a pull request could try to change them. The protection for that is a code owner review. Files that control the automation are listed in .github/CODEOWNERS, and the branch ruleset requires a code owner to review changes to them.

Every third-party action used in the workflows is pinned to a full commit SHA, and Dependabot proposes updates. At the moment the only action is actions/checkout. The version of gitleaks is pinned with a checksum.

## When something fails

If the checker reports something you think is wrong, open the pull request anyway and explain. If the tool itself has a bug, open an issue with the file and the output, leaving out anything private. The unit tests in the tests folder cover the checker, and a fix should come with a test that fails without it.
