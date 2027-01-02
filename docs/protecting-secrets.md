# Protecting secrets

This repository is public, and anything committed to it stays readable even after the file is deleted. Treat any password or key that reaches a commit as exposed.

## What never goes in a commit

Never commit passwords, keys, tokens, certificates or connection strings with credentials. The same goes for real server names, internal IP addresses, company names, backups, exports, query results and anything else from a real system. Query plans, traces and "sample" CSV files often hold real values.

Write scripts so they don't need secrets. Use Windows authentication or the login already in use, ask for a credential at run time, or read it from an environment variable set outside the file.

## Use placeholders

Use an obvious stand-in wherever a script or document needs a value. The checker accepts these and rejects real-looking values.

| Instead of | Write |
|---|---|
| A real server name | myserver |
| A real database name | mydatabase |
| A password | A placeholder in angle brackets, or an environment variable such as $env:PGPASSWORD |
| An internal address | myserver.example.org, or a parameter |
| A table of real customers | Rows you make up in the script |

## Checks that protect the repository

Each layer catches what the others might miss, but none is perfect, so read your own diff before you push.

- The .gitignore file keeps environment files, keys, certificates, backups and exports out of your working copy, but it only stops accidental adds.
- Pre-commit hooks run the same checker as the pull request, on your computer at each commit.
- The "Check scripts" check on every pull request rejects forbidden file types and scans files for secrets. It also runs gitleaks over every commit in the pull request, so a secret that was added and later removed is still found. It reports the rule, file and line, never the value, and a pull request can't be merged while it fails.
- GitHub secret scanning and push protection block tokens and passwords they recognize, but not values they have no pattern for. The [repository settings guide](repository-settings.md) lists what is turned on.

## Set up the hooks

Do this once for each clone.

```bash
pip install pre-commit
pre-commit install
```

After that, a commit stops when something is wrong and says what to fix. Run `pre-commit run --all-files` to check everything. The first run takes a few minutes and needs network access to set up the hooks, including gitleaks. If a hook can't be set up, the pull request check still scans for secrets, and `python3 tools/check_scripts.py` needs nothing installed. With gitleaks installed, `make secrets` scans the working tree and the full history.

## If a secret gets committed

Assume it has been seen, and work in this order.

1. Rotate or revoke it by changing the password, deleting the key or revoking the token. This is the only step that fixes the problem.
2. Remove it from your branch. If you haven't pushed, you can rewrite your own local history.
3. If you already pushed, report it through the private link in the [security policy](../SECURITY.md), not in a public issue or comment, and don't paste the value.

Removing a secret from a branch doesn't remove it from forks, other people's copies or the pull request page. Rewriting history in the main repository is rare and is the maintainers' decision, so rotate first.

## Contact details

A contact in a script header is public and stays in Git history. Use a GitHub handle or your GitHub noreply address if you prefer not to share an email (see the [script header reference](script-header.md)). The checks don't treat email addresses as secrets.
