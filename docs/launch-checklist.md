# Launch checklist

This is the list to work through before the repository goes public. It links the issues that cover each part, records what has been applied and checked, and leaves the decisions that belong to the owner as open boxes. Nobody should tick a box they haven't confirmed themselves, and the go or no-go decision at the end belongs to the owner.

## Where each issue stands

| Issue | Topic | What was done | What is left |
|---|---|---|---|
| #4 | Launch scope | Recommendation prepared on the issue. | The owner picks the scope. |
| #5 | History and content review | Every branch and the whole history were scanned, and issues and pull requests were read. Nothing sensitive was found. The old branch with the MySQL folders was deleted at the owner's request. | The owner reviews the findings and signs off. |
| #6 | Branch protection | The ruleset is applied and tested. Access was reviewed and the findings are on the issue. jakeabel is the second maintainer. | The owner lowers the organization's default repository permission, and accepts the rules' limits. |
| #7 | Security policy | The policy is written and uses private vulnerability reporting. | A real security contact, and turning reporting on at launch. |
| #8 | Safety rules | [Script safety rules](script-safety-rules.md). | Nothing. |
| #9 | Review checklist | [Review and testing checklist](review-checklist.md). | Nothing. |
| #10 | CI and risky change approval | [Automated checks](automated-checks.md), with tests. The approval check was tried with a second reviewer, as described in the section on pull request tests below. | Try a pull request from a fork once the repository is public. |
| #11 | Secret scanning and dependencies | [Repository settings](repository-settings.md). | The owner accepts the remaining gaps. |
| #12 | Community | README, CONTRIBUTING, the code of conduct and [scope and triage](triage-and-labels.md). | A real contact for conduct reports. |
| #13 | Licensing and rights | [Licensing and attribution](licensing-and-attribution.md). | The owner confirms the copyright holder and the rights questions. |
| #14 | This checklist | It's here. | The go or no-go decision. |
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

The branch ruleset was applied last, after the setup pull request merged, because it can stop the maintainers' own merges. The steps and the result are recorded in the section on the main branch ruleset below.

## Things that can't be turned on yet

These depend on the repository being public, or on a person using the web interface.

- [ ] Turn on private vulnerability reporting. GitHub doesn't offer it for a private repository, and SECURITY.md relies on it.
- [ ] Set the approval for workflows from fork pull requests to all outside contributors.
- [ ] Check that forking is available after the repository is public.
- [ ] Restrict wiki editing to collaborators in the repository settings. GitHub doesn't expose this setting through its API.
- [ ] Open a pull request from a fork of the public repository and check that both checks run without secrets and with a read-only token. This can't be tested while forking is off.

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
- A pull request from a fork could not be tried, because forking is off while the repository is private.

## Things to tidy before launch

- [x] Look at the issue chooser page at /issues/new/choose in a browser that's signed in. Both forms are listed, and each one opens with its required fields marked. GitHub's API doesn't list issue forms, so this can only be confirmed by looking. The first version of the script request form had an unquoted Yes in a dropdown, which GitHub reads as a boolean, and it was fixed in a later pull request. A signed-in maintainer also sees a "Blank issue (Maintainers only)" link even when blank issues are off, so the logged-out check at launch is what confirms that other people can't use it.
- [ ] A third-party status called continuous-integration/jenkins/pr-merge appears on pull requests and fails with "This commit cannot be built". It doesn't come from this repository's workflows and isn't required, but it will confuse contributors. Remove the webhook or the integration that posts it, or fix its job, before launch.
- [x] Delete the old branch copilot/setup-dba-scripts-repo. It still contained the MySQL folders that were removed from the main branch. The owner approved deleting it, and it had no commits that weren't already in the main branch.
- [ ] Confirm that the person with admin access who isn't a member of the organization should keep it.
- [ ] A repository webhook sends push and pull request events to a server outside GitHub, and it has TLS certificate checking turned off. It isn't part of this repository's files and nothing here depends on it. Confirm that it's yours and that it's still wanted, then turn certificate checking on or remove it, in the repository's webhook settings, before launch. It was left in place because removing it could break something that the owner relies on.
- [ ] Decide whether the personal email addresses in the author lines of old commits are acceptable. Git history can't be changed without rewriting it, so this is better decided now than after launch.
- [ ] Check that the website's links to this repository still work, and update the address of the repository in its footer and buttons if the name changes.
- [ ] Read the website's about page against what is true. It says that the site keeps no copy of the scripts, but its list contains copies, and it promises that each script is tested on every platform it supports. Make the text match how the project really works.

## Decisions that belong to the owner

- [ ] Launch scope. The recommendation is to launch with the scripts already drafted on the website, put through the review process on this page, before adding others.
- [x] Who approves risky changes, and who is the second maintainer. The owner chose jakeabel as the second maintainer and reviewer.
- [ ] After the organization's default repository permission is lowered, check that jakeabel still has write access on the repository, because it's the direct access that keeps the approval rules working.
- [ ] Who receives security reports and conduct reports, with a real address if there is one. The policies use GitHub's private reporting until then.
- [ ] The copyright holder in the LICENSE file. The recommendation is to keep DBAGarage, with contributors keeping the copyright in their own scripts.
- [ ] Any accepted risks in the branch protection and dependency settings.
- [ ] Go or no-go for making the repository public.

## Checking the launch

After the repository is public, work through the list of things that couldn't be turned on, then check these from a logged-out browser.

- The README, the docs and the templates show and every link works.
- The "Request a script" and "Report a problem" forms open, and blank issues are off.
- The pull request template shows in a new pull request.
- The security policy's reporting link opens the private report form.
- Nothing in the code, the issues or the pull requests contains a secret, a private name or real data.
