#!/usr/bin/env python3
"""List the script catalog from the headers of the scripts in the repository.

    python tools/catalog.py                    a Markdown table
    python tools/catalog.py --format json      every header field as JSON
    python tools/catalog.py --format site      the fields the dbagarage.com Scripts section uses

Only scripts in sql-server/<topic>/<language>/ and postgres/<topic>/<language>/ are listed, and
only when their header passes the checks. Scripts with a broken header are
skipped with a warning on stderr. Contact details are never listed.
"""

from __future__ import annotations

import argparse
import collections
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
        if info.kind != "catalog" or ext not in script_header.EXTENSIONS or len(info.parts) != 4:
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
    """Make the ids unique.

    The same file name can be used on both platforms, or in two language folders, which is
    encouraged because it helps people find the matching scripts. The website needs one id per
    script, so a shared name gets the platform as a prefix when it is used on both platforms,
    and the language folder as a suffix when it is used in two languages on one platform. If
    that still isn't enough, the id is the whole path, and any other script whose id then
    matches one of those gets its whole path too. If two paths still give the same id, a number
    is added to the end of the later ones.
    """
    def folders(entry):
        return entry["file"].split("/")

    groups = {}
    for entry in entries:
        groups.setdefault(entry["id"], []).append(entry)
    renamed = []
    for entry in entries:
        same = groups[entry["id"]]
        if len(same) == 1:
            renamed.append(entry)
            continue
        platform, _topic, language = folders(entry)[:3]
        new_id = entry["id"]
        if len({folders(o)[0] for o in same}) > 1:
            new_id = f"{platform}-{new_id}"
        if len({folders(o)[2] for o in same if folders(o)[0] == platform}) > 1:
            new_id = f"{new_id}-{language}"
        renamed.append(dict(entry, id=new_id))

    def path_id(entry):
        return posixpath.splitext(entry["file"])[0].replace("/", "-")

    while True:
        counts = collections.Counter(e["id"] for e in renamed)
        if all(e["id"] == path_id(e) for e in renamed if counts[e["id"]] > 1):
            break
        renamed = [dict(e, id=path_id(e)) if counts[e["id"]] > 1 else e for e in renamed]
    taken, seen, result = set(counts), set(), []
    for entry in renamed:
        if entry["id"] in seen:
            n = 2
            while f"{entry['id']}-{n}" in taken:
                n += 1
            entry = dict(entry, id=f"{entry['id']}-{n}")
            taken.add(entry["id"])
        seen.add(entry["id"])
        result.append(entry)
    return result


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
        "language": entry["language"],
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
