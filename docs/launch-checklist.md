# Launch checklist

This is the list that was worked through for launch. It links the issues that cover each part, records what has been applied and checked, and leaves the decisions that belong to the owner as open boxes. The owner made the repository public, and everything that had to wait for that was then turned on and tried, as the sections below record. Nobody should tick a box they haven't confirmed themselves.

## Where each issue stands

| Issue | Topic | What was done | What is left |
|---|---|---|---|
| #4 | Launch scope | Recommendation prepared on the issue. | The owner picks the scope. |
| #5 | History and content review | Every branch and the whole history were scanned, and issues and pull requests were read. Nothing sensitive was found. The old branch with the MySQL folders was deleted at the owner's request. | The owner reviews the findings and signs off. |
| #6 | Branch protection | The ruleset is applied and tested. Access was reviewed and the findings are on the issue. jakeabel is the second maintainer. | The owner lowers the organization's default repository permission, and accepts the rules' limits. |
| #7 | Security policy | The policy is written, and private vulnerability reporting is on. | A real security contact, or the owner accepting the private form as the only channel. |
| #8 | Safety rules | [Script safety rules](script-safety-rules.md). | Nothing. |
| #9 | Review checklist | [Review and testing checklist](review-checklist.md). | Nothing. |
| #10 | CI and risky change approval | [Automated checks](automated-checks.md), with tests. The approval check was tried with a second reviewer, and a pull request from a fork ran both checks with a read-only token, as described in the section on pull request tests below. | Nothing. |
| #11 | Secret scanning and dependencies | [Repository settings](repository-settings.md) and [protecting secrets](protecting-secrets.md). Each layer was tried with made up secrets, as described in the section on secrets below. | The owner accepts the remaining gaps and names who watches the alerts. |
| #12 | Community | README, CONTRIBUTING, the code of conduct and [scope and triage](triage-and-labels.md). | A real contact for conduct reports. |
| #13 | Licensing and rights | [Licensing and attribution](licensing-and-attribution.md). | The owner confirms the copyright holder and the rights questions. |
| #14 | This checklist | It's here, and the launch checks below were run after the repository became public. | The owner reads the open items and closes the issue. |
| #15 | Templates | Script templates and issue forms, opened in the GitHub issue creation flow from a signed-in account. | Nothing. |
| #16 | Pull request template | The pull request template, tried with a script change and a documentation-only change. | Nothing. |
| #17 | How-to | [How to contribute](how-to-contribute.md), kept in the repository, with a wiki home page that points to it. | Restrict wiki editing to collaborators. |

## Settings that were applied and checked

These were applied with the repository administrator account and read back from GitHub afterwards.

- [x] Secret scanning, push protection, generic password detection, validity checks and AI detection are on.
- [x] Dependabot alerts and Dependabot security updates are on.
- [x] GitHub Actions only allows GitHub-owned actions, and requires full commit SHAs.
- [x] The default workflow token is read only, and workflows can't approve pull requests.
- [x] Branches are deleted after a pull request merges.
- [x] Labels for the status flow, platform and approval notes exist.
- [x] The wiki is on, and its home page points to the guides in the repository.
- [x] Private vulnerability reporting is on.
- [x] Approval for workflows from fork pull requests is set to all outside contributors, and forking is on.
- [x] Code scanning with CodeQL is on for Python and GitHub Actions.

The branch ruleset was applied last, after the setup pull request merged, because it can stop the maintainers' own merges. The steps and the result are recorded in the section on the main branch ruleset below.

## Things that needed the repository to be public

- [x] Turn on private vulnerability reporting. It was turned on and read back. The report form asks for a GitHub sign-in, so it redirects to the login page when nobody is signed in, and SECURITY.md says what to do without an account.
- [x] Set the approval for workflows from fork pull requests to all outside contributors. This was read back. It couldn't be tried as an outside contributor, because the account used for testing belongs to the organization, so the setting itself is the evidence.
- [x] Check that forking is available. It is, and a fork was used for the pull request test below.
- [ ] Restrict wiki editing to collaborators in the repository settings. GitHub doesn't expose this setting through its API, so the owner has to check it in the web interface.
- [x] Open a pull request from a fork and check that both checks run without secrets and with a read-only token. Both checks ran, the log showed a token with read access only and no secret source, and the approval check could still read the reviews.

## The main branch ruleset

- [x] The ruleset is applied, and its settings were read back from GitHub.
- [x] A direct push to the main branch is refused, with a message that a pull request and both checks are required.
- [x] A pull request is blocked until the checks, the approval and the code owner review are in place. The pull request that recorded these results was merged with the administrator bypass, which also shows that the bypass works.
- [ ] Lower the organization's default repository permission. It is set to admin, which gives every organization member admin access to this repository, including the ability to change its settings and use the ruleset bypass. Write or read is the usual choice. It is an organization-wide setting that affects other repositories, so it was left alone here.
- [ ] Turn on the two-factor authentication requirement for the organization, because it isn't required today and a public project should not depend on members remembering to turn it on.

## What was tried in pull requests

The pull request template and the approval check were tried on real pull requests, so that what is written in the guides has been seen working.

- A pull request that changed only an issue form and a test passed both checks, because it had no script in it. The pull request that recorded these results changed only documentation, and it passed both checks as well.
- GitHub's API reports the pull request template as detected for the repository, and the new pull request form in a signed-in browser showed every section of the template. When a branch has a single commit, GitHub puts that commit's message above the template, which is harmless and can be deleted.
- A draft pull request that added a script with the label Makes changes passed the "Check scripts" check and failed the "Risky change approval" check. The message named the file, the reason, and the commit that needed an approval. It was closed without merging.
- A comment review on that pull request did not count as an approval, and an attempt to approve it as its own author was refused by GitHub, which is the single maintainer limit in practice.
- A second test pull request tried the path with two reviewers. The risky change approval check failed while nobody had approved. After jakeabel approved the latest commit, a run triggered by the review passed and GitHub showed the pull request as approved, but it stayed blocked, because the earlier failed run was still on the same commit. Re-running that failed run cleared the block. When a new commit was pushed, jakeabel's approval was dismissed, the check failed again on the new commit, and a second approval followed by a re-run cleared it again. So an approval from someone other than the author works, an approval on an older commit doesn't count, and one re-run after each approval is needed.
- Because of that, the check no longer starts on review events. It runs when a pull request is opened or gets a new commit, and the reviewer re-runs it after approving, which is written up in the automated checks guide. The change was made in a pull request after these tests, so the new workflow itself gets its first real use on the next flagged pull request.
- The new flow was tried once more on a later pull request. The approval check failed, jakeabel approved the latest commit, a single re-run of the failed check turned it green, and the pull request stayed blocked until the automatic Copilot review comment was resolved. After that GitHub showed it as approved and ready to merge.
- A pull request from a fork added a script labelled Makes changes. Both checks ran. The log listed the token permissions as read only for contents, metadata and pull requests, and the secret source as none. The approval check read the reviews with that token and failed with a message that no designated reviewer had approved yet. The pull request was closed and the branch deleted. The fork itself, amyabelsql/scripts, is still there and can be deleted from its settings.

## What was tried against secrets

Each layer was tried with made up values that work nowhere, on throwaway branches that were deleted or closed afterwards.

- The .gitignore file refused git add for .env, .env.production, prod.env, a .pem file, id_rsa, .pgpass, a .bak file, a .csv file and appsettings.Production.json.
- With the pre-commit hooks installed in a fresh clone, a forced .env file, a script with a password inside a connection string, a GitHub style token in a markdown file and a private key block were each stopped at commit time, and the output hid the values.
- Push protection blocked a push that had a password in a .env file and in a connection string. It didn't block a made up token in the exact format of a GitHub token, which means it can't be shown with a fake value. The settings page explains what that does and doesn't tell us.
- A pull request that added a token and removed it in the next commit failed the "Check scripts" check through the gitleaks scan, which proves the scan reads the commits and not only the final files. A pull request that force-added a .env file, a .pem file, a .bak file and a connection string with a password failed the same check for each one. The messages never showed the values, and the password did not appear anywhere in the logs.
- A push ruleset that refuses sensitive file names can't be used, because GitHub doesn't allow push rules on public repositories.


## Things to tidy before launch

- [x] Look at the issue chooser page at /issues/new/choose in a browser that's signed in. Both forms are listed, and each one opens with its required fields marked. GitHub's API doesn't list issue forms, so this can only be confirmed by looking. The first version of the script request form had an unquoted Yes in a dropdown, which GitHub reads as a boolean, and it was fixed in a later pull request. A signed-in maintainer also sees a "Blank issue (Maintainers only)" link even when blank issues are off, so the logged-out check at launch is what confirms that other people can't use it.
- [ ] A third-party status called continuous-integration/jenkins/pr-merge appears on pull requests and fails with "This commit cannot be built". It doesn't come from this repository's workflows and isn't required, but it will confuse contributors. Remove the webhook or the integration that posts it, or fix its job, before launch.
- [x] Delete the old branch copilot/setup-dba-scripts-repo. It still contained the MySQL folders that were removed from the main branch. The owner approved deleting it, and it had no commits that weren't already in the main branch.
- [ ] Confirm that the person with admin access who isn't a member of the organization should keep it.
- [ ] Delete the personal fork amyabelsql/scripts that was used for the fork pull request test, if it isn't wanted.
- [ ] Decide whether to keep Discussions and projects turned on. They came on with the public repository and have no posts yet.
- [ ] Decide whether the automatic Copilot code review should stay on. Its unresolved comments block merging until someone resolves them, and it doesn't come from a file in this repository.
- [ ] A repository webhook sends push and pull request events to a server outside GitHub, and it has TLS certificate checking turned off. It isn't part of this repository's files and nothing here depends on it. Confirm that it's yours and that it's still wanted, then turn certificate checking on or remove it, in the repository's webhook settings, before launch. It was left in place because removing it could break something that the owner relies on.
- [ ] Decide whether the personal email addresses in the author lines of old commits are acceptable. Git history can't be changed without rewriting it, so this is better decided now than after launch.
- [ ] Check that the website's links to this repository still work, and update the address of the repository in its footer and buttons if the name changes.
- [ ] Update the website's script list for the new folders. The platform id becomes sql-server, the categories become the topic folders, and each script's file path changes. [The catalog and the website](catalog-and-site.md) lists exactly what to change and suggests where each of the twelve scripts could go.
- [ ] Read the website's about page against what is true. It says that the site keeps no copy of the scripts, but its list contains copies, and it promises that each script is tested on every platform it supports. Make the text match how the project really works.

## Decisions that belong to the owner

- [ ] Launch scope. The recommendation is to launch with the scripts already drafted on the website, put through the review process on this page, before adding others.
- [x] Who approves risky changes, and who is the second maintainer. The owner chose jakeabel as the second maintainer and reviewer.
- [ ] After the organization's default repository permission is lowered, check that jakeabel still has write access on the repository, because it's the direct access that keeps the approval rules working.
- [ ] Who receives security reports and conduct reports, with a real address if there is one. The policies use GitHub's private reporting until then.
- [ ] The copyright holder in the LICENSE file. The recommendation is to keep DBAGarage, with contributors keeping the copyright in their own scripts.
- [ ] Any accepted risks in the branch protection and dependency settings.
- [x] Go or no-go for making the repository public. The owner made it public.

## Checking the launch

After the repository was public, these were checked without signing in, using plain page requests.

- [x] The README, the docs, the security policy, the code of conduct, the license, the wiki, the issue and pull request lists and the folders for each platform all open.
- [x] The links on the wiki home page all point at files that exist on the main branch.
- [x] The community profile reports a health score of 87 percent. The only item missing is the issue template, which GitHub's API doesn't report for issue forms, and the forms themselves were seen in the chooser.
- [x] The private report form asks for a sign-in, as expected for a private channel.
- [x] The full history, every branch, the issues and the pull requests were scanned for secrets, and nothing was found. The scans are described on issue #5. The personal email addresses in old commit author lines are an open item in the tidy list above.

To repeat these checks later, open the same pages in a private browser window, and look at the list of pull request checks on a new pull request.
