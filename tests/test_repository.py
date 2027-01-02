"""Checks on the repository itself, so the documents, templates and workflows can't drift apart."""

import os
import re
import subprocess
import unittest

import helpers
from helpers import ROOT, RepoCase

import check_scripts
import layout
import risk_scan
import script_header

TEMPLATES = {
    "templates/tsql-script.sql": "sql-server/health-checks/t-sql/my-script.sql",
    "templates/postgresql-script.sql": "postgres/health-checks/sql/my-script.sql",
    "templates/powershell-script.ps1": "sql-server/health-checks/powershell/my-script.ps1",
}

FILLED_IN = {
    "script name": "Blocked sessions",
    "author": "Test Author",
    "contact": "@testauthor",
    "description": "Lists the sessions that are waiting on another session.",
    "supported versions": "{platform} 2016 and later",
    "tested on": "{platform} 2022",
    "safety label": "Read-only",
    "changes made": "None",
    "required permissions": "VIEW SERVER STATE",
    "dependencies": "None",
    "usage": "Run it in any database.",
    "expected output": "One row per blocked session.",
    "risks": "Low. It only reads a view.",
    "last updated date": "2026-06-01",
}


def read(rel):
    with open(os.path.join(ROOT, *rel.split("/")), encoding="utf-8") as handle:
        return handle.read()


def tracked_and_new_files():
    listed = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard"], cwd=ROOT, capture_output=True, text=True)
    if listed.returncode != 0:
        return None
    return [n for n in listed.stdout.splitlines() if n and os.path.exists(os.path.join(ROOT, n))]


class Templates(RepoCase):
    def test_the_real_templates_pass_the_checker_as_templates(self):
        for rel in TEMPLATES:
            with self.subTest(template=rel):
                result = check_scripts.check_file(ROOT, rel)
                self.assertEqual([i for i in result.issues if i.severity == "error"], [], rel)
                self.assertEqual(result.kind, "template")

    def test_unfilled_templates_cannot_pass_as_scripts(self):
        for rel, target in TEMPLATES.items():
            with self.subTest(template=rel):
                self.write(target, read(rel))
                self.assertIn("header-placeholder", self.codes(target, "error"))

    def test_filled_in_templates_pass_as_scripts(self):
        for rel, target in TEMPLATES.items():
            with self.subTest(template=rel):
                platform = "PostgreSQL" if target.startswith("postgres") else "SQL Server"
                lines = []
                for line in read(rel).split("\n"):
                    match = re.match(r"^([A-Za-z ]+): (<.*>)$", line)
                    if match and match.group(1).lower() in FILLED_IN:
                        line = f"{match.group(1)}: {FILLED_IN[match.group(1).lower()].format(platform=platform)}"
                    lines.append(line)
                self.write(target, "\n".join(lines))
                result = self.check(target)
                self.assertEqual([i.code for i in result.issues if i.severity == "error"], [], target)

    def test_templates_show_every_header_field(self):
        for rel in TEMPLATES:
            text = read(rel)
            for label, _ in script_header.FIELDS:
                with self.subTest(template=rel, field=label):
                    self.assertIn(label.capitalize() + ":", text)

    def test_template_bodies_pass_the_risk_scan(self):
        languages = {"templates/tsql-script.sql": "tsql", "templates/postgresql-script.sql": "pgsql", "templates/powershell-script.ps1": "powershell"}
        for rel, language in languages.items():
            with self.subTest(template=rel):
                self.assertEqual(risk_scan.scan_text(read(rel), language), [])


class Gitignore(unittest.TestCase):
    def ignored(self, path):
        return subprocess.run(["git", "check-ignore", "-q", "--no-index", path], cwd=ROOT).returncode == 0

    def test_credentials_backups_and_exports_are_ignored(self):
        for path in [
            ".env",
            ".env.production",
            "server.pem",
            "private.key",
            "cert.pfx",
            ".pgpass",
            "pg_service.conf",
            "appsettings.Development.json",
            "connectionstrings.json",
            "prod.bak",
            "data.mdf",
            "customers.csv",
            "report.xlsx",
            "plan.sqlplan",
            "terraform.tfstate",
        ]:
            with self.subTest(path=path):
                self.assertTrue(self.ignored(path), path)

    def test_scripts_and_docs_are_not_ignored(self):
        for path in [
            "sql-server/health-checks/t-sql/blocked-sessions.sql",
            "postgres/maintenance/sql/vacuum-one-table.sql",
            "sql-server/backup/powershell/last-backup.ps1",
            "templates/tsql-script.sql",
            "docs/how-to-contribute.md",
            "tools/check_scripts.py",
            "tests/fixtures/valid/tsql-read-only.sql",
            ".github/workflows/check-scripts.yml",
        ]:
            with self.subTest(path=path):
                self.assertFalse(self.ignored(path), path)


class Workflows(unittest.TestCase):
    def workflows(self):
        folder = os.path.join(ROOT, ".github", "workflows")
        return {name: read(f".github/workflows/{name}") for name in sorted(os.listdir(folder)) if name.endswith((".yml", ".yaml"))}

    def test_there_are_workflows(self):
        self.assertTrue(self.workflows())

    def test_no_workflow_uses_pull_request_target(self):
        for name, text in self.workflows().items():
            active = "\n".join(line for line in text.split("\n") if not line.lstrip().startswith("#"))
            with self.subTest(workflow=name):
                self.assertNotIn("pull_request_target", active)

    def test_every_action_is_pinned_to_a_full_commit_sha(self):
        for name, text in self.workflows().items():
            for match in re.finditer(r"^\s*-?\s*uses:\s*(\S+)", text, re.M):
                with self.subTest(workflow=name, uses=match.group(1)):
                    self.assertRegex(match.group(1), r"@[0-9a-f]{40}$")

    def test_permissions_are_declared_and_read_only(self):
        for name, text in self.workflows().items():
            with self.subTest(workflow=name):
                block = re.search(r"^permissions:\n((?:[ ]{2}\S.*\n)+)", text, re.M)
                self.assertIsNotNone(block, "a top-level permissions block is required")
                for line in block.group(1).splitlines():
                    self.assertRegex(line.strip(), r": read$")

    def test_checkout_does_not_keep_credentials(self):
        for name, text in self.workflows().items():
            with self.subTest(workflow=name):
                self.assertIn("persist-credentials: false", text)

    def test_event_values_are_not_placed_in_shell_commands(self):
        for name, text in self.workflows().items():
            for step in re.finditer(r"run: \|?\n?((?:[ ]{10}.*\n?)+|.*)", text):
                with self.subTest(workflow=name):
                    self.assertNotIn("${{ github.event", step.group(1))
                    self.assertNotIn("${{ github.head_ref", step.group(1))

    def test_workflows_never_use_secrets(self):
        for name, text in self.workflows().items():
            with self.subTest(workflow=name):
                self.assertNotIn("secrets.", text)

    def test_every_gitleaks_scan_hides_the_values_it_finds(self):
        for name, text in {**self.workflows(), "Makefile": read("Makefile")}.items():
            for line in text.split("\n"):
                if re.search(r"gitleaks\S*\s+(git|dir)\b", line):
                    with self.subTest(file=name, line=line.strip()):
                        self.assertIn("--redact", line)

    def test_the_check_names_match_what_the_docs_and_ruleset_expect(self):
        names = " ".join(self.workflows().values())
        self.assertIn("name: Check scripts", names)
        self.assertIn("name: Risky change approval", names)


class ConsistentPolicies(unittest.TestCase):
    """Each policy has one home, and everything else has to agree with it."""

    def test_every_changes_made_value_is_explained_in_the_header_reference(self):
        text = read("docs/script-header.md")
        for category in risk_scan.CATEGORIES:
            with self.subTest(category=category):
                self.assertIn(category, text)

    def test_the_pull_request_template_covers_the_contributor_fields(self):
        text = read(".github/PULL_REQUEST_TEMPLATE.md")
        for heading in ["Related issue", "Language", "Supported versions", "Safety label", "What it changes", "Required permissions", "Dependencies", "Known risks", "Versions tested", "Setup", "Expected and actual results", "Not tested", "MIT"]:
            with self.subTest(heading=heading):
                self.assertIn(heading, text)
        for word in ["delete", "update", "insert", "drop", "truncate", "alter", "permissions", "configuration", "dynamic SQL"]:
            with self.subTest(word=word):
                self.assertIn(word, text)

    def test_the_folders_match_the_layout_the_docs_and_the_readmes(self):
        doc = read("docs/how-to-contribute.md")
        readme = read("README.md")
        for topic, (_, description) in layout.TOPICS.items():
            with self.subTest(topic=topic):
                self.assertIn(f"| {topic} | {description} |", doc)
        for platform, info in layout.PLATFORMS.items():
            with self.subTest(platform=platform):
                folder = os.path.join(ROOT, platform)
                on_disk = sorted(name for name in os.listdir(folder) if os.path.isdir(os.path.join(folder, name)))
                self.assertEqual(on_disk, sorted(info["topics"]), "the folders and tools/layout.py have to agree")
                self.assertIn(platform + "/", readme)
                platform_readme = read(f"{platform}/README.md")
                for language in info["languages"]:
                    extension = layout.LANGUAGES[language][1]
                    self.assertIn(f"{language} for {extension} files", platform_readme)
                    self.assertIn(f"{language} for {extension} files", doc)
                    self.assertIn(f"{language} ({extension} files)", readme)
                for topic in info["topics"]:
                    topic_readme = read(f"{platform}/{topic}/README.md")
                    self.assertIn(layout.TOPICS[topic][1], topic_readme)
                    for language in info["languages"]:
                        self.assertIn(f"| {language} |", topic_readme)
                    self.assertIn(f"({topic}/)", platform_readme)
                    self.assertIn(topic + "/", readme)

    def test_the_request_form_offers_the_same_topics_as_the_layout(self):
        text = read(".github/ISSUE_TEMPLATE/request-a-script.yml")
        block = text[text.index("id: topic"):]
        options = re.findall(r"^\s+-\s+(.+?)\s*$", block[: block.index("validations")], re.M)
        titles = {title for title, _ in layout.TOPICS.values()}
        self.assertEqual(set(options) - {"Not sure"}, titles)

    def test_mysql_is_not_a_platform(self):
        self.assertNotIn("mysql", check_scripts.PLATFORMS)
        self.assertFalse(os.path.exists(os.path.join(ROOT, "mysql")))

    def test_issue_form_options_are_not_read_as_yaml_booleans(self):
        # GitHub reads the forms as YAML 1.1, where a bare Yes, No, On or Off is a
        # boolean, and a form with a non-text dropdown option is silently not offered.
        bare = re.compile(r"^\s*-\s+(y|n|yes|no|on|off|true|false|null|~)\s*$", re.IGNORECASE)
        directory = os.path.join(ROOT, ".github", "ISSUE_TEMPLATE")
        for name in sorted(os.listdir(directory)):
            if not name.endswith((".yml", ".yaml")):
                continue
            for number, line in enumerate(read(".github/ISSUE_TEMPLATE/" + name).splitlines(), 1):
                with self.subTest(form=name, line=number):
                    self.assertIsNone(bare.match(line), "quote this value so it stays text: " + line.strip())

    def test_the_old_header_template_still_links_to_the_new_home(self):
        text = read("SQL_HEADER_TEMPLATE.md")
        self.assertIn("docs/script-header.md", text)
        for rel in TEMPLATES:
            self.assertIn(rel, text)

    def test_designated_reviewers_file_is_valid(self):
        import approval_gate

        self.assertTrue(approval_gate.parse_reviewers(read(".github/designated-reviewers.txt")))

    def test_every_designated_reviewer_is_also_a_code_owner(self):
        import approval_gate

        owners = set(re.findall(r"@([A-Za-z0-9-]+)", read(".github/CODEOWNERS")))
        owners = {name.lower() for name in owners}
        for reviewer in approval_gate.parse_reviewers(read(".github/designated-reviewers.txt")):
            with self.subTest(reviewer=reviewer):
                self.assertIn(reviewer.lower(), owners)


class Documents(unittest.TestCase):
    BANNED = ["leverage", "seamless", "robust", "fell short", "reached for", "the big idea", "delve", "game-changer"]

    def markdown_files(self):
        files = tracked_and_new_files()
        if files is None:
            self.skipTest("this is not a Git checkout")
        return [f for f in files if f.endswith(".md") and not f.startswith("tests/")]

    def test_relative_links_and_anchors_resolve(self):
        link = re.compile(r"(?<!\!)\[[^\]]*\]\(([^)\s]+)\)")
        for rel in self.markdown_files():
            text = re.sub(r"```.*?```", "", read(rel), flags=re.S)
            for target in link.findall(text):
                if re.match(r"^[a-z][a-z0-9+.-]*:", target, re.I):
                    continue
                path, _, anchor = target.partition("#")
                destination = os.path.normpath(os.path.join(os.path.dirname(os.path.join(ROOT, rel)), path)) if path else os.path.join(ROOT, rel)
                with self.subTest(file=rel, link=target):
                    self.assertTrue(os.path.exists(destination), f"{rel} links to {target}, which does not exist")
                    if anchor and destination.endswith(".md"):
                        self.assertIn(anchor, self.anchors(destination))

    @staticmethod
    def anchors(path):
        with open(path, encoding="utf-8") as handle:
            headings = re.findall(r"^#{1,6}\s+(.*)$", re.sub(r"```.*?```", "", handle.read(), flags=re.S), re.M)
        return {re.sub(r"[^\w\- ]", "", h.strip().lower()).replace(" ", "-") for h in headings}

    def test_writing_style(self):
        for rel in self.markdown_files() + [".github/PULL_REQUEST_TEMPLATE.md"]:
            text = read(rel)
            lowered = text.lower()
            with self.subTest(file=rel):
                self.assertNotIn("\u2014", text, "no em dashes")
                self.assertIsNone(re.search(r"\*\*[^*\n]{1,40}:\*\*", text), "no bold 'Label:' lead-ins")
                for phrase in self.BANNED:
                    self.assertNotIn(phrase, lowered, phrase)

    def test_docs_do_not_contain_secrets_or_real_contacts(self):
        import secret_scan

        for rel in self.markdown_files():
            with self.subTest(file=rel):
                errors = [f for f in secret_scan.scan_secrets(read(rel)) if f.severity == "error"]
                self.assertEqual(errors, [])

    def test_every_guide_is_in_the_docs_index(self):
        index = read("docs/README.md")
        for name in sorted(os.listdir(os.path.join(ROOT, "docs"))):
            if name.endswith(".md") and name != "README.md":
                with self.subTest(guide=name):
                    self.assertIn(f"({name})", index)


if __name__ == "__main__":
    unittest.main()
