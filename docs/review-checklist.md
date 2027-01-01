# Review and testing checklist

A script is published because a person read it and ran it, and the repository says so. This page is how that happens the same way every time. Contributors use it to test before they open a pull request, and maintainers use it to review. The pull request form asks for the results, so what you record here is what ends up in front of the reviewer.

## Testing a script

Test on a machine where nothing matters. A throwaway container is the quickest way, and it gives a reviewer the same setup you used. Generate the password on your own machine and keep it out of files, shell history you share, and the pull request.

For SQL Server, start a container like this. The image needs an x86 processor or emulation, so on some Apple laptops it won't run, and in that case you should record the version as not tested.

```bash
export MSSQL_SA_PASSWORD="$(openssl rand -base64 18)"
docker run -d --name dbagarage-test-mssql -e ACCEPT_EULA=Y -e MSSQL_SA_PASSWORD \
  -p 127.0.0.1:14330:1433 mcr.microsoft.com/mssql/server:2022-latest
```

For PostgreSQL, the equivalent is shorter.

```bash
export POSTGRES_PASSWORD="$(openssl rand -base64 18)"
docker run -d --name dbagarage-test-pg -e POSTGRES_PASSWORD \
  -p 127.0.0.1:15432:5432 postgres:16
```

Use the image tag that matches the version you want to test, and leave the container running between tests so you don't wait for it to start each time. The ports are bound to 127.0.0.1 so the server can't be reached from the network. Run the script with a login that has only the permissions in its header, because a script that works as an administrator might still fail for everyone else.

For each version you test, check these things.

- The script runs to the end with no errors on an instance that has some activity, and also on one that's nearly empty, since monitoring scripts often break when a view has no rows.
- The output matches what the header says under Expected output.
- For a script that makes changes, the preview shows exactly what would happen, nothing changes until the switch is on, and the change does what the description says. Then check the effects in the database, and not only the message the script prints.
- The script fails in a reasonable way when given a wrong name or missing permission.

If the script needs a feature, a module or an extension, test with it installed and say so in Dependencies.

## What to record

Write the results in the pull request, using the boxes in the form. A reviewer needs to see the platform and exact versions, how you set the test up, what you ran, what you expected and what you got, and anything you couldn't check. That is enough for someone else to repeat the test, and it keeps test claims honest.

## Versions and platforms you can't test

Nobody has every version of every database. When you can't test something, leave it out of Tested on, write Not tested followed by the reason if you tested nothing at all, and state it in the pull request. Supported versions can still include versions you didn't test when the script only uses features that those versions documented, and the header and pull request should say which ones you are relying on documentation for.

Reviewers and maintainers follow the same rule. Nobody writes "tested" on a script, in a review or anywhere on the website, unless someone ran it on that version. A maintainer who tests an extra version adds a comment with the version and the result.

## What a reviewer checks

Go through the list in order. Leave a comment on anything that needs a change, and approve only when every item is settled.

### Header and files

- Every header field is filled in and matches the [script header reference](script-header.md).
- The script is in the right platform and topic folder, and its name follows the [naming convention](file-naming-and-layout.md).
- Names the script creates are lowercase with underscores, and names it reads are spelled the way the catalog spells them, so it works on case sensitive servers and on PostgreSQL. See [names inside your scripts](file-naming-and-layout.md#names-inside-your-scripts).
- The contact is something the author is happy to publish.
- If the script is adapted from somewhere else, the source and license are named, and the license is compatible with MIT. See the [licensing guide](licensing-and-attribution.md).
- The file is saved as UTF-8 and the automated checks are green.
- No passwords, keys, real server names, real data or exports are in the script, the pull request or the comments.

### Correctness

- The description matches what the code does, and the code reads no more data than it needs. Filters are applied early and the query is simple enough to understand at a glance.
- It behaves on the versions listed under Supported versions. A feature that only exists in a newer version is either avoided or mentioned.
- Output columns are named clearly, and the numbers mean what the header says they mean.

### Safety and permissions

- The safety label is right, and Changes made lists every kind of change the script can make. Comment on anything the automated check found, and on anything it couldn't see, such as work done by another script or a stored procedure.
- A script that makes changes follows the [script safety rules](script-safety-rules.md). It previews first, needs an explicit opt-in, names its targets, and explains what can't be undone.
- The Required permissions are the smallest set that works. Ask the author to try it with a low-privilege login if it isn't clear.

### Impact and sensitive output

- Risks describes load, locking and blocking honestly, and the script limits itself where it can.
- The output can't expose something that the header doesn't warn about, such as query text, user names, host names or connection details.

### Testing

- The test evidence in the pull request names the platform and exact versions, the setup, the results and the limits.
- The reviewer ran the script too whenever they can, and records the version and result in a comment.
- Anything untested is clearly marked as untested in the header and the pull request.

## Approval and sign-off

The sign-off is the approving review on the pull request. Write a line with it that says what you checked and what you ran, for example "Ran on PostgreSQL 16, read the code, checked the header." That line is the record that the script was reviewed, so it shouldn't say more than you did.

Scripts that change things, and scripts the checker couldn't read, also need an approval from a designated reviewer on the latest commit before the pull request can be merged. After you approve one, re-run the failed "Risky change approval" check so that it reads your review, because it doesn't start by itself. The [automated checks guide](automated-checks.md) explains how that's enforced and who the designated reviewers are. A reviewer can't approve their own pull request, so the project needs more than one reviewer before it can review all of its own work.

## Rejecting or asking for more

Ask for changes when the header is incomplete, when the label doesn't match the code, when the test evidence is missing or claims more than was done, or when a change can't be previewed and the script doesn't say so. Reject a script when it contains secrets or real data, when its license can't be used here, when it's outside the project's scope, or when the risk is larger than the benefit. Explain the reason, so that the author can fix it or take the script somewhere that suits it better.
