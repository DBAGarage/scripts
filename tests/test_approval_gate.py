import contextlib
import io
import json
import os
import subprocess
import unittest

import helpers
from helpers import RepoCase, fixture_text, with_header

import approval_gate

HEAD = "a" * 40
OLD = "b" * 40


def review(user, state, commit=HEAD, when="2026-06-01T10:00:00Z"):
    return {"user": {"login": user}, "state": state, "commit_id": commit, "submitted_at": when}


class Evaluate(unittest.TestCase):
    def decide(self, reviews, author="contributor", designated=("maintainer",)):
        return approval_gate.evaluate(reviews, HEAD, author, designated)

    def test_no_reviews_means_no_approval(self):
        self.assertFalse(self.decide([]).approved)

    def test_a_designated_approval_on_the_current_commit_counts(self):
        decision = self.decide([review("maintainer", "APPROVED")])
        self.assertTrue(decision.approved)
        self.assertEqual(decision.approvers, ["maintainer"])

    def test_an_approval_of_an_older_commit_does_not_count(self):
        decision = self.decide([review("maintainer", "APPROVED", commit=OLD)])
        self.assertFalse(decision.approved)
        self.assertEqual(decision.stale, ["maintainer"])

    def test_an_approval_from_someone_who_is_not_designated_does_not_count(self):
        self.assertFalse(self.decide([review("random-person", "APPROVED")]).approved)

    def test_the_author_cannot_approve_their_own_pull_request(self):
        decision = self.decide([review("maintainer", "APPROVED")], author="maintainer")
        self.assertFalse(decision.approved)

    def test_names_are_compared_without_regard_to_case(self):
        self.assertTrue(self.decide([review("Maintainer", "APPROVED")], designated=("MAINTAINER",)).approved)
        self.assertFalse(self.decide([review("Maintainer", "APPROVED")], author="maintainer").approved)

    def test_comments_do_not_count_as_approval(self):
        self.assertFalse(self.decide([review("maintainer", "COMMENTED")]).approved)

    def test_a_dismissed_approval_does_not_count(self):
        reviews = [review("maintainer", "APPROVED", when="2026-06-01T10:00:00Z"), review("maintainer", "DISMISSED", when="2026-06-01T11:00:00Z")]
        self.assertFalse(self.decide(reviews).approved)

    def test_a_later_change_request_replaces_an_earlier_approval(self):
        reviews = [review("maintainer", "APPROVED", when="2026-06-01T10:00:00Z"), review("maintainer", "CHANGES_REQUESTED", when="2026-06-01T11:00:00Z")]
        decision = self.decide(reviews)
        self.assertFalse(decision.approved)
        self.assertEqual(decision.blockers, ["maintainer"])

    def test_a_later_approval_replaces_an_earlier_change_request(self):
        reviews = [review("maintainer", "CHANGES_REQUESTED", when="2026-06-01T10:00:00Z"), review("maintainer", "APPROVED", when="2026-06-01T11:00:00Z")]
        self.assertTrue(self.decide(reviews).approved)

    def test_a_comment_after_an_approval_does_not_undo_it(self):
        reviews = [review("maintainer", "APPROVED", when="2026-06-01T10:00:00Z"), review("maintainer", "COMMENTED", when="2026-06-01T11:00:00Z")]
        self.assertTrue(self.decide(reviews).approved)

    def test_one_designated_change_request_blocks_even_with_another_approval(self):
        reviews = [review("maintainer", "APPROVED"), review("second", "CHANGES_REQUESTED")]
        self.assertFalse(self.decide(reviews, designated=("maintainer", "second")).approved)

    def test_review_order_in_the_list_does_not_matter(self):
        older = review("maintainer", "CHANGES_REQUESTED", when="2026-06-01T10:00:00Z")
        newer = review("maintainer", "APPROVED", when="2026-06-01T11:00:00Z")
        self.assertTrue(self.decide([newer, older]).approved)

    def test_pending_reviews_without_a_date_are_ignored(self):
        pending = {"user": {"login": "maintainer"}, "state": "APPROVED", "commit_id": HEAD, "submitted_at": None}
        self.assertFalse(self.decide([pending]).approved)

    def test_a_deleted_reviewer_account_is_ignored(self):
        ghost = {"user": None, "state": "APPROVED", "commit_id": HEAD, "submitted_at": "2026-06-01T10:00:00Z"}
        self.assertFalse(self.decide([ghost]).approved)


class ReviewerList(unittest.TestCase):
    def test_comments_blank_lines_and_at_signs_are_handled(self):
        self.assertEqual(approval_gate.parse_reviewers("# who can approve\n\n@Maintainer  # owner\nsecond\n"), {"maintainer", "second"})

    def test_a_line_that_is_not_a_username_is_an_error(self):
        with self.assertRaises(approval_gate.GateError):
            approval_gate.parse_reviewers("not a username\n")


class GateRun(RepoCase):
    """Runs the gate on a real Git history with a base commit and a pull request commit."""

    def git(self, *args):
        result = subprocess.run(
            ["git", "-c", "user.name=Test", "-c", "user.email=test@users.noreply.github.com", "-c", "commit.gpgsign=false", *args],
            cwd=self.root,
            check=True,
            capture_output=True,
            text=True,
        )
        return result.stdout.strip()

    def build(self, files, reviewers="maintainer\n"):
        self.write("README.md", "hello\n")
        if reviewers is not None:
            self.write(".github/designated-reviewers.txt", reviewers)
        self.git("init", "-q", "-b", "main")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "base")
        base = self.git("rev-parse", "HEAD")
        self.git("checkout", "-q", "-b", "feature")
        for rel, text in files.items():
            self.write(rel, text)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "change")
        head = self.git("rev-parse", "HEAD")
        return base, head

    def gate(self, base, head, reviews, author="contributor"):
        path = os.path.join(self.root, ".git", "reviews.json")
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(reviews, handle)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = approval_gate.main(["--root", self.root, "--base-sha", base, "--head-sha", head, "--author", author, "--reviews-file", path])
        return code, out.getvalue()

    def test_a_docs_only_change_passes_without_any_review(self):
        base, head = self.build({"docs/guide.md": "more words\n"})
        code, output = self.gate(base, head, [])
        self.assertEqual(code, 0)
        self.assertIn("No script in this pull request needs extra approval", output)

    def test_a_read_only_script_passes_without_any_review(self):
        base, head = self.build({"sql-server/health-checks/t-sql/blocked-sessions.sql": fixture_text("valid", "tsql-read-only.sql")})
        self.assertEqual(self.gate(base, head, [])[0], 0)

    def test_a_script_that_makes_changes_needs_an_approval(self):
        base, head = self.build({"sql-server/maintenance/t-sql/update-statistics-preview.sql": fixture_text("valid", "tsql-makes-changes.sql")})
        code, output = self.gate(base, head, [])
        self.assertEqual(code, 1)
        self.assertIn("update-statistics-preview.sql", output)
        self.assertIn("No approval yet", output)

    def test_a_designated_approval_on_the_head_commit_passes(self):
        base, head = self.build({"sql-server/maintenance/t-sql/update-statistics-preview.sql": fixture_text("valid", "tsql-makes-changes.sql")})
        self.assertEqual(self.gate(base, head, [review("maintainer", "APPROVED", commit=head)])[0], 0)

    def test_an_approval_from_before_a_new_push_no_longer_counts(self):
        base, head = self.build({"sql-server/maintenance/t-sql/update-statistics-preview.sql": fixture_text("valid", "tsql-makes-changes.sql")})
        code, output = self.gate(base, head, [review("maintainer", "APPROVED", commit=OLD)])
        self.assertEqual(code, 1)
        self.assertIn("older commit", output)

    def test_the_author_cannot_approve(self):
        base, head = self.build({"sql-server/maintenance/t-sql/update-statistics-preview.sql": fixture_text("valid", "tsql-makes-changes.sql")})
        self.assertEqual(self.gate(base, head, [review("maintainer", "APPROVED", commit=head)], author="maintainer")[0], 1)

    def test_a_script_with_a_risky_statement_and_a_read_only_label_fails_the_gate_too(self):
        text = with_header() + "DELETE FROM dbo.t WHERE id = 1;\n"
        base, head = self.build({"sql-server/maintenance/t-sql/tidy.sql": text})
        self.assertEqual(self.gate(base, head, [])[0], 1)

    def test_a_script_that_cannot_be_read_needs_an_approval(self):
        base, head = self.build({"sql-server/health-checks/t-sql/blocked-sessions.sql": with_header().encode("utf-16")})
        self.assertEqual(self.gate(base, head, [])[0], 1)

    def test_a_pull_request_cannot_add_itself_to_the_reviewer_list(self):
        base, head = self.build(
            {
                "sql-server/maintenance/t-sql/update-statistics-preview.sql": fixture_text("valid", "tsql-makes-changes.sql"),
                ".github/designated-reviewers.txt": "contributor\n",
            }
        )
        code, _ = self.gate(base, head, [review("contributor", "APPROVED", commit=head)], author="someone-else")
        self.assertEqual(code, 1)

    def test_a_missing_reviewer_list_fails_closed(self):
        base, head = self.build({"sql-server/maintenance/t-sql/update-statistics-preview.sql": fixture_text("valid", "tsql-makes-changes.sql")}, reviewers=None)
        code, output = self.gate(base, head, [review("maintainer", "APPROVED", commit="x")])
        self.assertEqual(code, 2)
        self.assertIn("fails to be safe", output)

    def test_missing_input_is_an_error_not_a_pass(self):
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            self.assertEqual(approval_gate.main(["--root", self.root]), 2)


if __name__ == "__main__":
    unittest.main()
