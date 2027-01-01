# Launch checklist

This is the list to work through before the repository goes public. It links the issues that cover each part, records what has been applied and checked, and leaves the decisions that belong to the owner as open boxes. Nobody should tick a box they haven't confirmed themselves, and the go or no-go decision at the end belongs to the owner.

## Where each issue stands

| Issue | Topic | What was done | What is left |
|---|---|---|---|
| #4 | Launch scope | Recommendation prepared on the issue. | The owner picks the scope. |
| #5 | History and content review | Every branch and the whole history were scanned, and issues and pull requests were read. Nothing sensitive was found. | The owner reviews the findings and picks who signs off. |
| #6 | Branch protection | The ruleset is designed and documented, with its single maintainer limit. | The owner accepts the limit, and adds a second maintainer when possible. |
| #7 | Security policy | The policy is written and uses private vulnerability reporting. | A real security contact, and turning reporting on at launch. |
| #8 | Safety rules | [Script safety rules](script-safety-rules.md). | Nothing. |
| #9 | Review checklist | [Review and testing checklist](review-checklist.md). | Nothing. |
| #10 | CI and risky change approval | [Automated checks](automated-checks.md), with tests. | A second designated reviewer, so that the approval can cover the owner's own changes. |
| #11 | Secret scanning and dependencies | [Repository settings](repository-settings.md). | The owner accepts the remaining gaps. |
| #12 | Community | README, CONTRIBUTING, the code of conduct and [scope and triage](triage-and-labels.md). | A real contact for conduct reports. |
| #13 | Licensing and rights | [Licensing and attribution](licensing-and-attribution.md). | The owner confirms the copyright holder and the rights questions. |
| #14 | This checklist | It's here. | The go or no-go decision. |
| #15 | Templates | Script templates and issue forms. | Nothing. |
| #16 | Pull request template | The pull request template. | Nothing. |
| #17 | How-to | [How to contribute](how-to-contribute.md), kept in the repository, with the wiki as a pointer. | Create the wiki home page by hand. |

## Settings that were applied and checked

These were applied with the repository administrator account and read back from GitHub afterwards.

- [x] Secret scanning, push protection, generic password detection, validity checks and AI detection are on.
- [x] Dependabot alerts and Dependabot security updates are on.
- [x] GitHub Actions only allows GitHub-owned actions, and requires full commit SHAs.
- [x] The default workflow token is read only, and workflows can't approve pull requests.
- [x] Branches are deleted after a pull request merges.
- [x] Labels for the status flow, platform and approval notes exist.

The branch ruleset is applied last, after the setup pull request merges, because it can stop the maintainers' own merges. The steps and the result are recorded in the section on the main branch ruleset below.

## Things that can't be turned on yet

These depend on the repository being public, or on a person using the web interface.

- [ ] Turn on private vulnerability reporting. GitHub doesn't offer it for a private repository, and SECURITY.md relies on it.
- [ ] Set the approval for workflows from fork pull requests to all outside contributors.
- [ ] Check that forking is available after the repository is public.
- [ ] Create the first wiki page from the web interface, paste the text from the how-to pointer, and restrict wiki editing to collaborators. GitHub can't create a wiki page through its API.
- [ ] Open a pull request from a fork of the public repository and check that both checks run without secrets and with a read-only token. This can't be tested while forking is off.

## The main branch ruleset

- [ ] The ruleset is applied and its settings are read back from GitHub.
- [ ] A direct push to the main branch is refused.
- [ ] A pull request can't be merged without the checks, the approval and the code owner review, and the result is recorded here.

## Things to tidy before launch

- [ ] Delete the old branch copilot/setup-dba-scripts-repo. It still contains the MySQL folders that were removed from the main branch, and anyone who clones the public repository would see them.
- [ ] Confirm that the person with admin access who isn't a member of the organization should keep it.
- [ ] Decide whether the personal email addresses in the author lines of old commits are acceptable. Git history can't be changed without rewriting it, so this is better decided now than after launch.
- [ ] Check that the website's links to this repository still work, and update the address of the repository in its footer and buttons if the name changes.
- [ ] Read the website's about page against what is true. It says that the site keeps no copy of the scripts, but its list contains copies, and it promises that each script is tested on every platform it supports. Make the text match how the project really works.

## Decisions that belong to the owner

- [ ] Launch scope. The recommendation is to launch with the scripts already drafted on the website, put through the review process on this page, before adding others.
- [ ] Who approves risky changes, and who is the second maintainer.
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
