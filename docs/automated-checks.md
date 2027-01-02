# Automated checks

Two checks run on every pull request and every push to the main branch. Both are small Python programs (Python 3.9 or newer, nothing to install) that only read files. They never connect to a database or run a submitted script, so they are safe on a pull request from a stranger. If one fails, the [how-to guide](how-to-contribute.md) has the short version of what to do.

## Running the checks yourself

Run the checks before you push. They are the same ones the pull request runs. On macOS and Linux, use `python3` in place of `py`.

| Make target | Direct command (Windows) | What it does |
|---|---|---|
| make check | py tools\check_scripts.py | Checks every file. |
| make check-changed | py tools\check_scripts.py --changed-since origin/main | Checks files changed compared with origin/main. |
| make test | py -m unittest discover -s tests | Runs the unit tests for the checker. |

The exit code is 1 when something must be fixed and 0 otherwise. Files flagged for a reviewer are reported but don't fail the check. The pre-commit hooks can run it on each commit (see [protecting secrets](protecting-secrets.md)).

## The "Check scripts" check

It fails the pull request for any of these, and names the file, line and problem each time.

- A script has no header, or a header field is missing, empty, a placeholder or invalid ([script header reference](script-header.md)).
- A script is in the wrong folder, its extension doesn't match its language folder, or its name breaks the [naming convention](file-naming-and-layout.md).
- A file in a platform folder isn't a script or a README, such as a Windows batch file.
- Two paths differ only by capital letters, such as docs/Guide.md and docs/guide.md, which can't both exist in a clone on Windows or macOS.
- A Read-only script contains something that changes state, or a Makes changes script changes something its Changes made field doesn't list.
- The license of adapted code is missing or can't be used here.
- A file can't be read as UTF-8 text, so it can't be checked. That includes UTF-16 files (SSMS saves them with some options), invalid UTF-8, binary files, files over 2 MB and symbolic links. Save it again as UTF-8.
- A forbidden file type is present, such as an environment file, key, certificate, password file, connection string file, backup, database file or data export.
- Something looks like a secret, such as a private key, a known token format, a password in a connection string or URL, or a password assigned to a literal value. The message never prints the value.

Warnings don't fail the build. They cover internal IP addresses, network share paths and internal host names, which are often real names that should be placeholders. Email addresses are never treated as secrets.

gitleaks also scans every commit in the pull request, because a secret added and removed within the same pull request is still exposed in the history. It runs even when the file check fails, so one run lists every problem.

## Finding risky operations

The scan reads the whole of every script, whether or not its header says it changes anything, because a small edit can change how old lines behave. It looks for anything that changes data, objects, permissions or settings, plus maintenance commands such as VACUUM, REINDEX and DBCC, operating system commands, dynamic SQL, running procedures or anonymous blocks, and access to files or outside addresses. These match the values of the Changes made field.

What the scan can see depends on the language.

| Language | How it reads the file | What it can't see |
|---|---|---|
| T-SQL | Reads keywords from code, ignoring comments, strings and quoted names. Handles mixed case and multi-line statements, and treats temporary tables and table variables as scratch space. Notes SQLCMD and similar client commands. | Code built at run time, procedures stored elsewhere, and other files. |
| PostgreSQL SQL and PL/pgSQL | Same as T-SQL, and reads dollar-quoted function and DO bodies. Notes psql commands such as \copy, \i and \gexec. | Same as T-SQL, plus statements that another session or a called function would run. |
| PowerShell | Matches commands and SQL text by pattern, without parsing. | Code built at run time, aliases, splatting, and other modules. |
| Bash | Matches commands and SQL text by pattern, without parsing. | Code built at run time, and other files or programs. |

A statement inside a string, such as `'DELETE FROM t'`, is reported as possible dynamic SQL. Text that only mentions a word, like 'Update complete', is ignored.

### False positives and limits

The scan points a reviewer at the right lines. It isn't proof that a script is safe, and it sometimes flags something harmless, such as a name that looks like a keyword. No comment or setting turns a finding off, because a script that could silence its own check would protect nobody. If a finding is a false alarm, say so in the pull request and let a designated reviewer decide. Whether the risks are well described and the script is a good idea stays with the reviewer, who follows the [review and testing checklist](review-checklist.md).

## The "Risky change approval" check

Some changes need a second person to look at them before they are merged. A pull request needs that approval when any script in it is flagged, which means the scan found a risky operation, the header says Makes changes, or the checker couldn't read or scan the file or its header is invalid. Pull requests that change only documentation, or only add read-only scripts with no findings, pass right away.

For a flagged pull request, the check passes only when a designated reviewer has approved the current head commit and no designated reviewer is asking for changes. It is a required status check in the branch ruleset and reads the reviews from the GitHub API. The rules are these.

- Only an approving review counts. A comment doesn't, and a label or checkbox can't satisfy the check because the author controls them.
- The approval must be on the current head commit. A new push sets earlier approvals aside.
- The pull request author can't approve their own pull request, even if they are on the designated list.
- A person's latest approval, change request or dismissal replaces their earlier one.
- If the check can't finish, for example because the list of designated reviewers is missing, it fails.

### After you approve, re-run the check

A flagged pull request shows "Risky change approval" as failed until a designated reviewer approves, so it is red when opened. After approving, open the failed check and choose "Re-run failed jobs". Anyone with write access can do this.

The check runs again on every new commit but not when a review is submitted. GitHub keeps every run of a check, and a failed run blocks the merge even when a later run passes. In a test, a run started by a second reviewer's approval passed, but the earlier failed run on the same commit kept blocking the pull request, so re-running that one run is simpler.

### Who can approve

The designated reviewers are the usernames in .github/designated-reviewers.txt. The check reads the file from the base branch and not from the pull request, so a pull request can't add its own author. Changing the list needs a code owner review.

- The list holds individual usernames. Teams aren't supported because the check's read-only token can't list team members.
- Everyone listed should have write access, so their review also counts for branch protection.
- The designated reviewers are amyabelsql, jakeabel and Jordan-A-Boich. Any of them can approve another's risky changes, but nobody can approve their own pull request. If only the author is available, a flagged change can't be approved, and the only way forward is the administrator bypass in the branch ruleset. Explain its use in the pull request.

The [repository settings guide](repository-settings.md) describes the ruleset.

### Pull requests from forks

Both workflows use the pull_request trigger with read-only permissions and no secrets, so a pull request from a fork can read the reviews and nothing else. They never use pull_request_target, which would give a stranger's code a write token.

The workflow files and the checker come from the pull request, so a pull request could try to change them. .github/CODEOWNERS lists the files that control the automation, and the branch ruleset requires a code owner to review changes to them. Every action is pinned to a full commit SHA, and the gitleaks download is pinned by version and checksum.

## When something fails

If you think the checker is wrong, open the pull request anyway and explain. For a bug in the tool, open an issue with the file and the output, leaving out anything private. A fix should include a test that fails without it.
