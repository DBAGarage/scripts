# Repository settings

Some of the protection for this repository lives in GitHub settings and not in files, so a setting can change without a commit and without anyone noticing. This page records what the settings should be, why each one matters, and what the limits are. The [launch checklist](launch-checklist.md) records what was applied and checked, and what still has to be done.

## Secret scanning and dependency alerts

| Setting | Value | Why it matters |
|---|---|---|
| Secret scanning | On | GitHub looks for known token and key formats in the code, issues and pull requests, and alerts the maintainers. |
| Push protection | On | Blocks a push that contains a known secret before it lands, and tells the person pushing why. |
| Generic password detection | On | Catches passwords that don't belong to a known provider, which is the kind that shows up in SQL scripts. |
| Validity checks and AI detection | On | Shows whether a detected token still works, and finds secrets that don't match a fixed pattern. |
| Dependabot alerts | On | Tells the maintainers when a dependency has a known vulnerability. |
| Dependabot security updates | On | Opens a pull request that fixes a vulnerable dependency. |
| Dependabot version updates | On for GitHub Actions | The file .github/dependabot.yml opens a weekly pull request when an action has a newer release. |

### What is and isn't covered

The repository has almost no dependencies. The tools use only the Python standard library, and the only workflow action is actions/checkout, pinned to a full commit SHA. The gitleaks download in the workflow is pinned by version and by checksum, and the pre-commit hooks are pinned to commit SHAs. Dependabot watches the workflow actions. It doesn't watch the pre-commit hooks or the gitleaks checksum, so whoever updates gitleaks has to change the version and the checksum together. If a package file is ever added, add its ecosystem to the Dependabot file in the same pull request.

Secret scanning covers the repository content, and it can't see a secret that is only on a contributor's computer. The pre-commit hooks and the checks in the pull request fill that gap.

### Who watches the alerts

Alerts go to people with admin access to the repository, and the repository owner is responsible for them. The owner should confirm that email notifications for security alerts are on, and should name a backup now that there is a second maintainer.

To handle a finding without exposing it, follow these steps. Don't paste the value into an issue, a comment or a chat. Revoke or rotate the secret first. Then close the alert with the reason "revoked", and leave a short note that says what was rotated and when, with no value in it. If a secret was committed by a contributor, contact them through a private channel.

## Actions and workflows

| Setting | Value | Why it matters |
|---|---|---|
| Allowed actions | GitHub-owned actions only | Nothing from an unknown publisher can run in this repository. |
| Require actions pinned to a full commit SHA | On | A tag can be moved to different code, but a SHA can't. |
| Default workflow token permissions | Read only | A workflow can't write to the repository unless a file says so explicitly. |
| Let Actions approve pull requests | Off | A workflow can't count as a reviewer. |
| Workflows from forks | No secrets and no write token | Code from a fork can't read secrets or change the repository. |
| Approval to run fork workflows | All outside contributors | A maintainer clicks approve before a first-time contributor's workflow runs. This is only available once the repository is public. |

Both workflows use the pull_request trigger. They must never be changed to pull_request_target, which runs with write access on code from a fork.

## The main branch ruleset

A branch ruleset is what turns the checks and the reviews into rules that can't be skipped by accident. It applies to the default branch, and it contains the rules below.

- The branch can't be deleted, and a force push is blocked, so history can't be rewritten.
- Changes arrive through a pull request with one approving review.
- New commits set earlier approvals aside, and the most recent push has to be approved by someone other than the person who pushed it.
- Files listed in .github/CODEOWNERS need a review from a code owner. That covers the workflows, the tools, the tests, the ignore and hook settings, the license and the security documents, so a pull request can't quietly weaken the checks that protect it.
- Conversations have to be resolved before merging.
- The "Check scripts" and "Risky change approval" checks have to pass.
- Repository administrators can bypass the rules, but only by way of a pull request. That is a deliberate escape hatch for a single-maintainer project, and anyone using it should say why in the pull request.

### Two maintainers, and the limit that remains

GitHub doesn't let a person approve their own pull request, and the ruleset requires an approval. The repository has two maintainers, amyabelsql and jakeabel, who are both listed in .github/CODEOWNERS and .github/designated-reviewers.txt, so each can review what the other sends. A pull request from either one is still blocked until the other approves it, or the administrator bypass is used, and the bypass should be kept for emergencies and explained in the pull request. If a third maintainer joins, add them to both files in the same pull request.

Write access has to come from somewhere that will last. jakeabel currently has it because the organization's default repository permission is admin, and lowering that default, which the launch checklist recommends, would take it away and leave the code owner rule with nobody to satisfy it. For that reason jakeabel was also added to the repository as a collaborator with write access, and that direct access stays when the default is lowered.

People who have only read access, including people invited to look at a private repository, can comment on pull requests, but their approvals don't count toward the required review.

### Plan and visibility limits

Branch rulesets, required status checks and code owner reviews work on this repository while it's private, on GitHub's Team plan. The ruleset was applied, read back, and a direct push to the main branch was refused with a message that a pull request and both checks are needed. Other features depend on the repository being public, and are listed in the next section. The ruleset counts an approval from anyone with write access, which is why the "Risky change approval" check keeps its own shorter list of designated reviewers for flagged changes.

GitHub adds one more rule parameter by default, which asks for an extra approval on pull requests that Copilot opens without a person attached to them. It doesn't affect pull requests from people, and it's fine to leave on.

Anyone with the admin role can use the bypass, not only the owner, and that includes everyone in the organization while the organization's default repository permission is admin. The owner should lower that default, require two-factor authentication for the organization, and give the admin role only to people who are meant to be able to merge without a review. The [launch checklist](launch-checklist.md) lists these as open items.

## What can only be done once the repository is public

| Setting | Why it waits |
|---|---|
| Private vulnerability reporting | GitHub doesn't offer it for a private repository. The security policy relies on it, so turn it on at launch. |
| Approval for workflows from fork pull requests | GitHub only offers this setting for public repositories. |
| Forking | Forking is off while the repository is private. Public repositories allow forks, which is how contributors will work. |
| Public visibility of security advisories | A published advisory needs a public repository to help anyone. |

## The wiki

The canonical how-to lives in the repository, in the docs folder, so it's reviewed like code and can't go out of date on its own. The wiki is switched on and its home page is a short map that links to the guides, so anyone who lands there is sent to the right place. The home page lives in the wiki's own Git repository, which is separate from this one, so changes to it aren't reviewed through a pull request here. Keep it to links and a few sentences so it has nothing to fall out of date.

GitHub can't create a wiki page from its API, and the wiki's Git repository doesn't exist until the first page is saved in the web interface, so a maintainer saved the first page by hand. After that the home page could be updated with Git like any other repository.

An open wiki can be edited by anyone who can see it when the repository is public, unless editing is limited to collaborators. Restrict wiki editing to collaborators in the repository settings before launch, or keep the wiki disabled, so that it can't be used to post spam or misleading instructions. GitHub doesn't expose that setting through its API, so it has to be checked in the web interface.
