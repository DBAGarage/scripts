#!/usr/bin/env python3
"""List the script catalog from the headers of the scripts in the repository.

    python tools/catalog.py                    a Markdown table
    python tools/catalog.py --format json      every header field as JSON
    python tools/catalog.py --format site      the fields the dbagarage.com Scripts section uses

Only scripts in sql-server/<topic>/ and postgres/<topic>/ are listed, and
only when their header passes the checks. Scripts with a broken header are
skipped with a warning on stderr. Contact details are never listed.
"""

from __future__ import annotations

import argparse
import json
import os
import posixpath
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import check_scripts  # noqa: E402
import layout  # noqa: E402
import script_header  # noqa: E402


def build_catalog(root: str):
    entries, skipped = [], []
    for rel in check_scripts.discover(root, [], None):
        info = check_scripts.classify(rel)
        ext = posixpath.splitext(rel)[1].lower()
        if info.kind != "catalog" or ext not in script_header.EXTENSIONS or len(info.parts) != 3:
            continue
        result = check_scripts.check_file(root, rel)
        if any(i.severity == "error" for i in result.issues) or result.header is None:
            skipped.append(rel)
            continue
        entry = script_header.catalog_entry(result.header)
        entry.update(
            {
                "id": posixpath.splitext(info.parts[-1])[0],
                "file": rel,
                "platform": info.parts[0],
                "category": info.parts[1],
            }
        )
        entries.append(entry)
    return sorted(entries, key=lambda e: (e["platform"], e["category"], e["name"].lower())), skipped


def unique_ids(entries):
    """Make the ids unique across platforms.

    A script that exists for both platforms can share a file name, which is encouraged because
    it helps people find the pair. The website needs one id per script, so when a file name is
    used on both platforms, each of them gets its platform folder as a prefix.
    """
    counts = {}
    for entry in entries:
        counts[entry["id"]] = counts.get(entry["id"], 0) + 1
    return [dict(e, id=f"{e['platform']}-{e['id']}") if counts[e["id"]] > 1 else e for e in entries]


def tags(entry):
    """Tags for the website, taken from the folder and the header so that nobody has to write them twice."""
    found = [layout.topic_title(entry["category"]), entry["language"], entry["safety"]]
    return [tag for i, tag in enumerate(found) if tag and tag not in found[:i]]


def site_entry(entry):
    return {
        "id": entry["id"],
        "name": entry["name"],
        "platform": entry["platform"],
        "category": layout.topic_title(entry["category"]),
        "tags": tags(entry),
        "safety": "read" if entry["safety"] == "Read-only" else "write",
        "summary": entry["description"],
        "version": entry["supported_versions"],
        "updated": entry["updated"],
        "perms": entry["required_permissions"],
        "file": entry["file"],
    }


def markdown(entries):
    lines = ["| Script | Platform | Category | Safety | Supported versions | Language |", "|---|---|---|---|---|---|"]
    for e in entries:
        cells = [f"[{e['name']}]({e['file']})", e["platform"], e["category"], e["safety"], e["supported_versions"], e["language"]]
        lines.append("| " + " | ".join(c.replace("|", "\\|") for c in cells) + " |")
    return "\n".join(lines)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="List the script catalog from script headers.")
    parser.add_argument("--root", default=os.getcwd())
    parser.add_argument("--format", choices=["markdown", "json", "site"], default="markdown")
    args = parser.parse_args(argv)
    entries, skipped = build_catalog(os.path.abspath(args.root))
    for rel in skipped:
        print(f"warning: {rel} was skipped because its header did not pass the checks. Run tools/check_scripts.py for details.", file=sys.stderr)
    entries = unique_ids(entries)
    if args.format == "json":
        print(json.dumps(entries, indent=2))
    elif args.format == "site":
        print(json.dumps([site_entry(e) for e in entries], indent=2))
    else:
        print(markdown(entries) if entries else "No scripts have been added yet.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
