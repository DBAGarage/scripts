# Review and testing checklist

A script is published only after a person has read it and run it. Contributors use this page to test before they open a pull request, and reviewers use it to review.

## Testing a script

Test on a machine where nothing matters, such as a throwaway container. Generate the password on your own machine and keep it out of files, shell history and the pull request.

For SQL Server, use this. The image needs an x86 processor or emulation, so on some Apple laptops record the version as not tested.

```bash
export MSSQL_SA_PASSWORD="$(openssl rand -base64 18)"
docker run -d --name dbagarage-test-mssql -e ACCEPT_EULA=Y -e MSSQL_SA_PASSWORD \
  -p 127.0.0.1:14330:1433 mcr.microsoft.com/mssql/server:2022-latest
```

For PostgreSQL, use this.

```bash
export POSTGRES_PASSWORD="$(openssl rand -base64 18)"
docker run -d --name dbagarage-test-pg -e POSTGRES_PASSWORD \
  -p 127.0.0.1:15432:5432 postgres:16
```

Change the image tag to test another version. The ports bind to 127.0.0.1, so only your machine can reach the server. Run the script with a login that has only the permissions in its header, because a script that works as an administrator can fail for everyone else.

For each version you test, check the following.

- The script runs to the end without errors on a busy instance and on a nearly empty one, since monitoring scripts often break when a view has no rows.
- The output matches Expected output in the header.
- For a script that makes changes, the preview shows exactly what would happen, nothing changes until the switch is on, and the change does what the description says. Check the result in the database, not the script's message.
- The script fails cleanly given a wrong name or a missing permission.

If the script needs a feature, module or extension, test with it installed and list it under Dependencies. In the pull request form, record the platform and exact versions, the setup, what you ran, what you expected, what you got, and anything you could not check.

## Versions you can't test

List only the versions you ran in Tested on, or write Not tested and the reason, and say so in the pull request. Supported versions can include untested versions if the script uses only features those versions document, and you should say you are relying on documentation. Nobody writes "tested" about a version, in a review or on the website, unless someone ran the script on it. A maintainer who tests another version comments with the version and result.

## What a reviewer checks

Go through the list, comment on anything that needs a change, and approve only when every item is settled.

### Header and files

- Every header field is filled in and matches the [script header reference](script-header.md).
- The script is in the right folder and its name follows the [naming rules](file-naming-and-layout.md).
- Names the script creates are lowercase with underscores, and names it reads are spelled exactly as the system defines them. See [names inside your scripts](file-naming-and-layout.md#names-inside-your-scripts).
- The contact is one the author is happy to publish.
- Adapted code names its source and license, and the license is compatible with MIT. See the [licensing guide](licensing-and-attribution.md).
- The file is UTF-8 and the automated checks pass.
- No passwords, keys, real server names or real data appear anywhere, including the pull request and comments.

### Correctness

- The description matches the code, and the code reads no more data than it needs, with filters applied early.
- It works on the versions under Supported versions, and a feature that exists only in a newer version is avoided or noted.
- Output columns are clearly named and mean what the header says.

### Safety and impact

- The safety label is right, and Changes made lists every kind of change. Comment on what the automated check found and on what it can't see, such as work done by a stored procedure.
- A script that makes changes follows the [script safety rules](script-safety-rules.md). It previews first, needs an opt-in, names its targets and says what can't be undone.
- Required permissions are the smallest set that works. If unsure, ask the author to try a low-privilege login.
- Risks describes load, locking and blocking honestly.
- The output exposes nothing the header doesn't warn about, such as query text, user names or host names.

### Testing

- The pull request records the platform, exact versions, setup and results, and marks anything untested.
- When possible, you run the script too and comment with the version and result.

## Approval and sign-off

The sign-off is the approving review on the pull request, with a line saying what you checked and ran, for example "Ran on PostgreSQL 16, read the code, checked the header." Don't claim more than you did.

Scripts that change things, and scripts the checker could not read, also need approval from a designated reviewer on the latest commit. After you approve one, re-run the failed "Risky change approval" check, because it does not start on its own. The [automated checks guide](automated-checks.md) explains the check and who the designated reviewers are. Reviewers can't approve their own pull requests, so the project needs more than one.

## Rejecting or asking for more

Ask for changes when the header is incomplete, the label doesn't match the code, test evidence is missing or overstated, or a change can't be previewed and the script doesn't say so. Reject a script that contains secrets or real data, has a license that can't be used here, is outside the project's scope, or carries more risk than benefit, and give the reason.
