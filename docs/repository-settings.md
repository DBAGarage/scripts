# Repository settings

Some of the protection for this repository lives in GitHub settings and not in files, so a setting can change without a commit. This page records what each setting should be and why. The [launch checklist](launch-checklist.md) records what was applied and what is still open.

## Secret scanning and dependency alerts

| Setting | Value | Why it matters |
|---|---|---|
| Secret scanning | On | Finds known token and key formats in code, issues and pull requests. |
| Push protection | On | Blocks a push that contains a known secret. |
| Generic password detection | On | Catches passwords with no known provider, the kind that shows up in SQL scripts. |
| Validity checks and AI detection | On | Shows whether a token still works and finds secrets that match no fixed pattern. |
| Dependabot alerts | On | Warns about a dependency with a known vulnerability. |
| Dependabot security updates | On | Opens a pull request that fixes a vulnerable dependency. |
| Dependabot version updates | On for GitHub Actions | .github/dependabot.yml opens a weekly pull request for a new action release. |

The tools use only the Python standard library, and the only workflow action is actions/checkout, pinned to a full commit SHA. Dependabot doesn't watch the pre-commit hooks (pinned to commit SHAs) or the gitleaks download (pinned by version and checksum), so change the gitleaks version and checksum together. If a package file is added, add its ecosystem to the Dependabot file in the same pull request.

Secret scanning can't see a secret that exists only on a contributor's computer. The pre-commit hooks and the pull request checks cover that.

### Handling an alert

Alerts go to people with admin access. amyabelsql reads them and jakeabel is the backup. Each of them should turn on email notifications for security alerts in their own GitHub notification settings, since that setting belongs to each person and can't be checked from the repository.

1. Don't paste the value into an issue, comment or chat.
2. Revoke or rotate the secret.
3. Close the alert as "revoked", with a note that says what was rotated and when, without the value.
4. If a contributor committed the secret, contact them privately.

## Actions and workflows

| Setting | Value | Why it matters |
|---|---|---|
| Allowed actions | GitHub-owned actions only | No action from an unknown publisher can run. |
| Require actions pinned to a full commit SHA | On | A tag can be moved to different code, and a SHA can't. |
| Default workflow token permissions | Read only | A workflow can't write to the repository unless its file asks for it. |
| Let Actions approve pull requests | Off | A workflow can't count as a reviewer. |
| Workflows from forks | No secrets and no write token | Fork code can't read secrets or change the repository. |
| Approval to run fork workflows | All outside contributors | A maintainer approves an outside contributor's workflow before it runs. |

Both workflows use the pull_request trigger. Never change them to pull_request_target, which runs fork code with write access.

## The main branch ruleset

The "Protect main" ruleset applies to the default branch.

- The branch can't be deleted, and force pushes are blocked.
- Changes arrive through a pull request with one approving review.
- New commits set earlier approvals aside, and the latest push must be approved by someone other than the person who pushed it.
- Files listed in .github/CODEOWNERS need a code owner's review. They cover the workflows, tools, tests, Makefile, scanner, hook and ignore settings, license, SECURITY.md and code of conduct, so a pull request can't weaken the checks that protect it.
- Conversations must be resolved before merging.
- The "Check scripts" and "Risky change approval" checks must pass.
- Administrators can bypass the rules, but only through a pull request. The pull request should say why.

GitHub adds a rule parameter that asks for an extra approval on pull requests Copilot opens without a person attached. It doesn't affect pull requests from people.

### Maintainers

Nobody can approve their own pull request. The maintainers, amyabelsql, jakeabel and Jordan-A-Boich, are listed in both .github/CODEOWNERS and .github/designated-reviewers.txt, so any of them can review another's work. A pull request from one of them waits for one of the others, or for an administrator bypass, which should be kept for emergencies. When a maintainer joins or leaves, change both files in the same pull request.

jakeabel and Jordan-A-Boich have write access only because the organization's default repository permission is admin. If that default is ever lowered, give them write access on this repository directly first, or the code owner rule may have nobody to satisfy it. Approvals from people with read access don't count.

### Limits

- The ruleset counts an approval from anyone with write access. The "Risky change approval" check keeps a shorter list of designated reviewers for flagged changes.
- An automatic Copilot code review can leave comments, and an unresolved comment blocks the merge. Resolve the thread, or have the owner turn the review off in the repository's Copilot settings. No file here controls it.
- Any admin can use the bypass, which means everyone in the organization while the organization's default repository permission is admin, plus the outside collaborator who has admin. The owner accepted both as risks, and the [launch checklist](launch-checklist.md) records them. Requiring two-factor authentication for the organization is still open.

Rulesets, required status checks and code owner reviews worked on GitHub's Team plan while the repository was private, and they still apply now that it is public. A direct push to the main branch was refused, with a message that a pull request and both checks are needed.

## Settings that need a public repository

These were unavailable while the repository was private. They were turned on and read back after it became public.

| Setting | Value | Why it matters |
|---|---|---|
| Private vulnerability reporting | On | Outside security reports reach the maintainers privately. SECURITY.md relies on it. |
| Approval for fork pull request workflows | All outside contributors | GitHub offers it only for public repositories. |
| Forking | On | Contributors send pull requests from forks. |
| Code scanning with CodeQL | On for Python and GitHub Actions | Reads the tools and workflows for common mistakes, such as untrusted text in a shell command. It is free for public repositories and isn't a required check. |
| Discussions and projects | On, at GitHub's defaults | They came on with the public repository and have no posts. The owner should decide whether to keep them. |
| Delegated bypass for push protection | On | A person whose push is blocked sends a request to the maintainers and can't override it alone. It was read back as on and not tried. |

## Push rules and push protection

Push rules are not available on public repositories, so a push ruleset that blocks file names or extensions can't be used (GitHub rejects it with "Source public repos cannot have push rules"). The pull request checks cover the same ground at merge time, and the forbidden file lists are in tools/secret_scan.py.

Push protection was tried with made up values that work nowhere.

- A password in a .env file and in a SQL Server connection string was blocked at push time as a generic password found by AI detection.
- A made up token in the exact format of a GitHub personal access token wasn't blocked and raised no alert, because push protection blocks only tokens GitHub recognizes as real. The gitleaks scan in the pull request catches that format.

Push protection is one layer among several, which the [guide to protecting secrets](protecting-secrets.md) lists.

## The wiki

The how-to guides live in the docs folder, so they are reviewed like code. The wiki is on, and its home page is a short map that links to them. That page lives in the wiki's own Git repository, so changes to it aren't reviewed here. Keep it to links and a few sentences. GitHub can't create a wiki page through its API, so a maintainer saved the first page by hand in the web interface.

Anyone can edit an open wiki on a public repository. Limit editing to collaborators in the repository settings, or disable the wiki, so it can't be used for spam. GitHub doesn't expose this setting through its API, so check it in the web interface.
