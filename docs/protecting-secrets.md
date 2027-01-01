# Protecting secrets

This repository is public, and everything committed to it stays readable for good, even after a file is deleted. A password or key that lands in a commit has to be treated as exposed. The best protection is to never put one in a script, and the rest of the setup exists to catch the times someone forgets.

## What never goes in a commit

Passwords, keys, tokens, certificates and connection strings with credentials never go in a commit. The same goes for real server names, internal IP addresses, company names, backups, exports, query results and anything else that came from a real system. It's easy to forget that a query plan, a trace or a CSV of "just a sample" can hold real values.

Write scripts so they don't need secrets at all. Use Windows authentication or the login the person is already using, ask for a credential at run time, or read it from an environment variable that is set outside the file.

## Use placeholders

When a script or a document needs to show a value, use an obvious stand-in.

| Instead of | Write |
|---|---|
| A real server name | myserver |
| A real database name | mydatabase |
| A password | A placeholder in angle brackets, or an environment variable such as $env:PGPASSWORD |
| An internal address | myserver.example.org, or leave it as a parameter |
| A real table of customers | Rows that you make up inside the script |

The checker accepts these stand-ins and rejects real-looking values, so a placeholder never trips it by mistake.

## What protects the repository

Several layers catch a mistake at different points, and each one covers what the others might miss.

- The .gitignore file keeps the usual suspects out of your working copy, such as environment files, keys, certificates, PostgreSQL password files, connection string files, backups, database files and exports. It only stops accidental adds, and someone can still force one.
- The pre-commit hooks run on your computer each time you commit. They check for private keys, large files and secrets, and they run the same checker that the pull request does.
- The "Check scripts" check on every pull request rejects forbidden file types and looks for secrets inside files. It also runs gitleaks over the commits in the pull request, so a secret that was added and then removed in a later commit is still found. Messages give the rule, the file and the line, and never the value. A pull request can't be merged while this check is failing.
- GitHub secret scanning and push protection watch the repository itself. Push protection stops a push that contains a token or password it recognizes before it lands, and that includes a password inside a .env file or a connection string. It doesn't know about a value it has no pattern for, which is why the other layers are there. The [repository settings guide](repository-settings.md) says what is turned on and what was tried.

None of these is perfect, and a clean result doesn't prove a commit is free of secrets. Please read your own diff before you push.

## Set up the hooks

You only need to do this once for each clone.

```bash
pip install pre-commit
pre-commit install
```

After that, a commit stops when something is wrong and tells you what to fix. To check everything at once, run `pre-commit run --all-files`. The first run takes a few minutes because pre-commit sets up the hooks, including gitleaks, and it needs network access to do that. If a hook can't be set up on your machine, the pull request check still scans for secrets, and `python3 tools/check_scripts.py` needs nothing installed.

If you have gitleaks installed, `make secrets` scans the working tree and the full history.

## If a secret gets committed

Assume it has been seen, and work in this order.

1. Rotate or revoke it first. Change the password, delete the key, or revoke the token, so that it no longer works. This is the only step that really fixes the problem.
2. Remove it from your branch, so that it isn't left in the files. If the commit has only been made on your computer and not pushed, you can amend or rewrite your own local history before you push.
3. If you've already pushed, tell a maintainer by using the private reporting link in the [security policy](../SECURITY.md) rather than a public issue or pull request comment. Don't paste the value into the report.

Removing the secret from a branch doesn't remove it from the copies others have made, from forks, or from the pull request page. Rewriting history in the main repository is a maintainers' decision and it is rare. It doesn't undo the exposure, and that's why rotation always comes first.

## Contact details

The contact in a script header is published with the script. Use a GitHub handle or your GitHub noreply address if you'd rather not share a personal email address. The [script header reference](script-header.md) explains how. The checks don't treat email addresses as secrets.
