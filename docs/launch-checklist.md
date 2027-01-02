# Launch checklist

This page records what was done to get the repository ready for contributors, what was checked, and what is still open. The repository is public. Tick a box only after you have confirmed the item yourself.

## Where each issue stands

| Issue | Topic | Status |
|---|---|---|
| #4 | Launch scope | Decided, see below. The 12 launch scripts are tracked in #37 to #48. |
| #5 | History and content review | Done and approved by the owner. Nothing sensitive was found. |
| #6 | Access and protection | Ruleset and Actions settings applied and checked. Two accepted risks are recorded below. The webhook is still open. |
| #7 | Security policy | Done. Private vulnerability reporting is the only channel. |
| #8 | Safety rules | [Script safety rules](script-safety-rules.md). |
| #9 | Review checklist | [Review and testing checklist](review-checklist.md). |
| #10 | CI and risky change approval | [Automated checks](automated-checks.md). |
| #11 | Secret scanning and dependencies | [Repository settings](repository-settings.md) and [protecting secrets](protecting-secrets.md). |
| #12 | Community | README, CONTRIBUTING, the code of conduct and [scope and triage](triage-and-labels.md). |
| #13 | Licensing and rights | [Licensing and attribution](licensing-and-attribution.md). MIT, copyright held by DBAGarage. |
| #14 | This checklist | Go decision recorded. Open until the launch scripts are added. |
| #15 | Templates | Script templates and issue forms. |
| #16 | Pull request template | Tried with a script change and a documentation-only change. |
| #17 | How-to | [How to contribute](how-to-contribute.md), with a wiki home page that links to it. |

## Decisions from the owner

- [x] Launch scope. Launch with the 12 scripts already drafted on the website, each reviewed first. Deferred for now are any scripts beyond those 12, and any script that makes changes until a second reviewer has read it. Each script has an issue, #37 to #48.
- [x] Second maintainer and reviewer. jakeabel. Jordan-A-Boich was added as a third code owner and reviewer later.
- [x] Security and conduct reports. Private vulnerability reporting only, answered by amyabelsql and jakeabel. No email address is published.
- [x] Security alerts. amyabelsql watches them and jakeabel is the backup.
- [x] License. MIT, with DBAGarage as the copyright holder. The owner confirmed that the website scripts are original work.
- [x] History and content review. Approved by the owner. The personal email addresses in old commit author lines are accepted.
- [x] Go decision. Approved by the owner. The repository was already public when this was recorded.

### Accepted risks for #6

The owner, amyabelsql, accepted both of these.

- The organization's default repository permission stays at admin. Every organization member has admin on this repository, including the settings and the ruleset bypass.
- The outside collaborator amyleaur444 keeps admin access.

## Settings applied and checked

These were applied with the administrator account and read back from GitHub afterwards.

- [x] Secret scanning, push protection, generic password detection, validity checks and AI detection are on.
- [x] Dependabot alerts and security updates are on, and Dependabot updates GitHub Actions.
- [x] CodeQL code scanning is on for Python and GitHub Actions.
- [x] Actions only allow GitHub-owned actions, pinned to full commit SHAs. The default token is read only and workflows can't approve pull requests.
- [x] Workflows from fork pull requests need approval for all outside contributors, and forking is on.
- [x] Private vulnerability reporting is on.
- [x] The main branch ruleset requires a pull request, a code owner review for the automation and policy files, approval of the last push, and both checks. Stale approvals are dismissed on new commits, and direct pushes and force pushes are refused.
- [x] Branches are deleted after a pull request merges.
- [x] The wiki is on, and its home page links to the guides in the repository.

Push rules that refuse sensitive file names aren't available on public repositories. The secret checks rely on .gitignore, the pre-commit hooks, the "Check scripts" check and GitHub push protection instead.

## What was tested

### Pull requests

- A pull request with no script passed both checks.
- A pull request that added a script labeled Makes changes passed "Check scripts" and failed "Risky change approval" until a designated reviewer approved the latest commit. The author could not approve their own pull request, and a comment review did not count.
- After jakeabel approved, one re-run of the failed check cleared the block. A new commit dismissed the approval, and a second approval and re-run cleared it again. For that reason the approval check runs on new commits and the reviewer re-runs it.
- A pull request from a fork ran both checks with a read-only token and no secrets.
- A pull request with two paths that differ only by case failed "Check scripts" with a clear message.

### Secrets

Each layer was tried with made up values on throwaway branches.

- .gitignore refused `git add` for .env files, key files, .pgpass, backups, exports and a production settings file.
- The pre-commit hooks stopped a forced .env file, a connection string with a password, a token and a private key at commit time, and hid the values.
- Push protection blocked a push with a password in a .env file and in a connection string. It did not block a made up token in the format of a GitHub token, so that case can't be shown with a fake value.
- A pull request that added a token and removed it in the next commit failed the gitleaks scan, so the scan reads commits and not only the final files. A pull request with force-added secret files failed the same check, and no value appeared in the logs.

### After the repository became public

- [x] The README, the docs, the security policy, the code of conduct, the license, the wiki, the issue and pull request lists and the platform folders open without signing in.
- [x] The wiki home page links point at files on the main branch.
- [x] The full history, every branch, the issues and the pull requests were scanned, and nothing was found.
- [x] The private report form asks for a sign-in, as expected for a private channel.
- [x] The issue chooser lists both forms, and each form marks its required fields.

To repeat these checks, open the same pages in a private browser window and read the checks on a new pull request.

## Still open for the owner

- [ ] Add the 12 launch scripts, #37 to #48. #14 stays open until they are merged, because each one needs a review and test evidence.
- [ ] Update the website's script list for the new folders. The platform id becomes sql-server, the categories become the topic folders and each file path changes. [The catalog and the website](catalog-and-site.md) lists the changes.
- [ ] Correct the website's about page. It says the site keeps no copy of the scripts, but its list contains copies, and it promises that each script is tested on every platform it supports.
- [ ] A repository webhook sends push and pull request events to a server outside GitHub, and TLS certificate checking is off. Confirm it is wanted, then turn checking on or remove it. A third-party status named continuous-integration/jenkins/pr-merge fails on pull requests and may come from the same place.
- [ ] Turn on the two-factor authentication requirement for the organization. It is an organization setting and isn't required today.
- [ ] Restrict wiki editing to collaborators in the repository settings. GitHub doesn't expose this setting through its API.
- [ ] Each maintainer turns on email notifications for security alerts in their own GitHub settings.
- [ ] Delete the test fork amyabelsql/scripts if it isn't wanted.
- [ ] Decide whether to keep Discussions and projects turned on. They have no posts yet.
- [ ] Decide whether the automatic Copilot code review stays on. Its unresolved comments block merging until someone resolves them.
