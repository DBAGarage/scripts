#!/usr/bin/env python3
"""Decide whether a pull request has the extra approval that risky scripts need.

Used by the "Risky change approval" workflow. It works like this:

1. Find the files the pull request adds or changes and scan them with the same
   code as tools/check_scripts.py.
2. If nothing is flagged, the check passes.
3. If something is flagged, the check passes only when a designated reviewer
   who is not the pull request author has approved the current head commit and
   no designated reviewer has an open change request.

The list of designated reviewers is read from the base branch, never from the
pull request, so a pull request cannot add its author to the list. A label or a
checkbox cannot satisfy the check. It only uses a read-only token and it never
runs any submitted code.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass, field

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import check_scripts  # noqa: E402

DESIGNATED_FILE = ".github/designated-reviewers.txt"
HANDLE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})$")


class GateError(Exception):
    """The check could not be completed. The workflow fails in that case."""


@dataclass
class Decision:
    approved: bool
    approvers: list = field(default_factory=list)
    blockers: list = field(default_factory=list)
    stale: list = field(default_factory=list)


def parse_reviewers(text: str) -> set:
    reviewers = set()
    for number, raw in enumerate(text.splitlines(), start=1):
        line = raw.split("#", 1)[0].strip().lstrip("@")
        if not line:
            continue
        if not HANDLE.match(line):
            raise GateError(f"{DESIGNATED_FILE} line {number} is not a GitHub username.")
        reviewers.add(line.lower())
    return reviewers


def evaluate(reviews, head_sha: str, author: str, designated) -> Decision:
    """Apply the approval rule to a list of reviews from the GitHub API."""
    designated = {d.lower() for d in designated}
    latest = {}
    dated = [(r.get("submitted_at") or "", i, r) for i, r in enumerate(reviews) if r.get("submitted_at") and r.get("user")]
    for _, _, review in sorted(dated, key=lambda item: (item[0], item[1])):
        if (review.get("state") or "").upper() in {"APPROVED", "CHANGES_REQUESTED", "DISMISSED"}:
            latest[review["user"]["login"].lower()] = review
    decision = Decision(False)
    for login, review in sorted(latest.items()):
        if login not in designated or login == author.lower():
            continue
        state = review["state"].upper()
        if state == "APPROVED":
            (decision.approvers if review.get("commit_id") == head_sha else decision.stale).append(login)
        elif state == "CHANGES_REQUESTED":
            decision.blockers.append(login)
    decision.approved = bool(decision.approvers) and not decision.blockers
    return decision


def fetch_reviews(api_url: str, repo: str, number: str, token: str):
    reviews, page = [], 1
    while True:
        url = f"{api_url}/repos/{repo}/pulls/{number}/reviews?per_page=100&page={page}"
        request = urllib.request.Request(
            url,
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": "2022-11-28",
                "User-Agent": "dbagarage-approval-gate",
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                batch = json.load(response)
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as error:
            raise GateError(f"Could not read the pull request reviews: {error}") from error
        reviews.extend(batch)
        if len(batch) < 100:
            return reviews
        page += 1


def read_designated(root: str, base_sha: str) -> set:
    shown = subprocess.run(["git", "show", f"{base_sha}:{DESIGNATED_FILE}"], cwd=root, capture_output=True, text=True, check=False)
    if shown.returncode != 0:
        raise GateError(f"{DESIGNATED_FILE} does not exist on the base branch, so nobody can approve flagged changes.")
    return parse_reviewers(shown.stdout)


def flagged_files(root: str, base_sha: str):
    rels = check_scripts.discover(root, [], base_sha)
    return [r for r in check_scripts.check_files(root, rels) if r.flagged]


def write_summary(lines):
    path = os.environ.get("GITHUB_STEP_SUMMARY")
    if path:
        with open(path, "a", encoding="utf-8") as handle:
            handle.write("\n".join(lines) + "\n")


def run(root, base_sha, head_sha, author, number, repo, api_url, token, reviews_file=None) -> int:
    flagged = flagged_files(root, base_sha)
    if not flagged:
        print("No script in this pull request needs extra approval.")
        write_summary(["## Risky change approval", "", "No script in this pull request needs extra approval."])
        return 0

    print("These files need approval from a designated reviewer:")
    for result in flagged:
        print(f"  {result.path}: {'; '.join(result.flag_reasons)}")

    designated = read_designated(root, base_sha)
    if not designated:
        raise GateError(f"{DESIGNATED_FILE} has no reviewers, so nobody can approve flagged changes.")
    if reviews_file:
        with open(reviews_file, encoding="utf-8") as handle:
            reviews = json.load(handle)
    else:
        reviews = fetch_reviews(api_url, repo, number, token)
    decision = evaluate(reviews, head_sha, author, designated)

    names = ", ".join(sorted(designated))
    lines = ["## Risky change approval", "", "These files need approval from a designated reviewer.", "", "| File | Why |", "|---|---|"]
    lines += [f"| {r.path} | {'; '.join(r.flag_reasons)} |" for r in flagged]
    if decision.approved:
        message = f"Approved on the current commit by {', '.join(decision.approvers)}."
        print(message)
        write_summary(lines + ["", message])
        return 0
    problems = []
    if decision.blockers:
        problems.append(f"{', '.join(decision.blockers)} asked for changes.")
    if decision.stale:
        problems.append(f"The approval from {', '.join(decision.stale)} is for an older commit, so it does not count any more.")
    if not decision.approvers:
        problems.append(
            f"No approval yet. An approving review on commit {head_sha[:7]} is needed from one of: {names}. "
            f"The pull request author ({author}) cannot approve their own pull request. "
            "After a designated reviewer approves, re-run this check so that it reads the new review."
        )
    for p in problems:
        print("::error::" + p)
    write_summary(lines + [""] + problems)
    return 1


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Require approval from a designated reviewer for flagged changes.")
    parser.add_argument("--root", default=os.getcwd())
    parser.add_argument("--base-sha", default=os.environ.get("BASE_SHA"))
    parser.add_argument("--head-sha", default=os.environ.get("HEAD_SHA"))
    parser.add_argument("--author", default=os.environ.get("PR_AUTHOR"))
    parser.add_argument("--pr-number", default=os.environ.get("PR_NUMBER"))
    parser.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY"))
    parser.add_argument("--reviews-file", help="read reviews from a JSON file instead of the GitHub API (for testing)")
    args = parser.parse_args(argv)
    missing = [n for n in ("base_sha", "head_sha", "author") if not getattr(args, n)]
    if missing or (not args.reviews_file and not (args.pr_number and args.repo and os.environ.get("GITHUB_TOKEN"))):
        print("Missing input. Set BASE_SHA, HEAD_SHA, PR_AUTHOR, PR_NUMBER, GITHUB_REPOSITORY and GITHUB_TOKEN.", file=sys.stderr)
        return 2
    try:
        return run(
            os.path.abspath(args.root),
            args.base_sha,
            args.head_sha,
            args.author,
            args.pr_number,
            args.repo,
            os.environ.get("GITHUB_API_URL", "https://api.github.com"),
            os.environ.get("GITHUB_TOKEN", ""),
            args.reviews_file,
        )
    except (GateError, SystemExit) as error:
        print(f"::error::The approval check could not finish, so it fails to be safe. {error}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
