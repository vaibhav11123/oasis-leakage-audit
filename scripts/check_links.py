#!/usr/bin/env python3
"""Fail when a reference in README.md or docs/HANDOVER.md does not resolve.

The class of defect this closes: a document pointing at a file, a heading or a claim row that does
not exist, or naming a commit that is not in the tree. A reader finds those; nobody else does.

    python3 scripts/check_links.py      # exit 1 on any dead reference
"""
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = ("README.md", "docs/HANDOVER.md")
LINK = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
BACKTICK_PATH = re.compile(r"`((?:docs|claims|research|experiments|scripts|runs|schema)/[A-Za-z0-9_./-]+)`")
COMMITISH = re.compile(r"(?<![0-9A-Za-z._/-])([0-9a-f]{7,40})(?![0-9A-Za-z._-])")


def slug(text):
    s = text.strip().lower()
    s = re.sub(r"[^a-z0-9 -]", "", s)
    return s.replace(" ", "-")


def headings(path):
    out = set()
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            m = re.match(r"^(#{1,6})\s+(.*)$", line)
            if m:
                out.add(slug(m.group(2)))
    return out


def claim_ids():
    ids = set()
    path = os.path.join(ROOT, "claims", "claim_table.csv")
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            ids.add(line.split(",", 1)[0].strip().lower())
    return ids


def check():
    ids = claim_ids()
    problems = []
    for doc in DOCS:
        path = os.path.join(ROOT, doc)
        if not os.path.exists(path):
            problems.append("%s: document missing" % doc)
            continue
        text = open(path, encoding="utf-8").read()
        targets = [(m.group(1), "link") for m in LINK.finditer(text)]
        targets += [(m.group(1), "path") for m in BACKTICK_PATH.finditer(text)]
        for target, kind in targets:
            if target.startswith(("http://", "https://", "mailto:", "tel:", "sms:")):
                continue
            frag = None
            if "#" in target:
                target, frag = target.split("#", 1)
            if target:
                candidates = [os.path.normpath(os.path.join(ROOT, target)),
                              os.path.normpath(os.path.join(ROOT, os.path.dirname(doc), target))]
                resolved = next((c for c in candidates if os.path.exists(c)), candidates[-1])
                if not os.path.exists(resolved):
                    problems.append("%s: %s does not exist (%s)" % (doc, target, kind))
                    continue
                rel = os.path.relpath(resolved, ROOT)
                # A file that exists only in this working tree is a dead link for a reader of a
                # clone: the interactive's screenshots were ignored by a `*.png` rule and the
                # link check passed while the bundle shipped without them.
                if subprocess.run(["git", "-C", ROOT, "ls-files", "--error-unmatch", "--", rel],
                                  capture_output=True).returncode != 0:
                    problems.append("%s: %s exists here but is not tracked by git, so a clone "
                                    "does not have it" % (doc, target))
                    continue
                if frag:
                    if rel.endswith(".md"):
                        if frag.lower() not in headings(resolved):
                            problems.append("%s: heading #%s not in %s" % (doc, frag, rel))
                    elif rel.endswith(".csv"):
                        if frag.lower() not in ids:
                            problems.append("%s: claim row %s not in %s" % (doc, frag, rel))
            elif frag:
                if frag.lower() not in headings(path):
                    problems.append("%s: heading #%s not in this document" % (doc, frag))
        for m in COMMITISH.finditer(text):
            h = m.group(1)
            if not re.fullmatch(r"[0-9a-f]{7,40}", h):
                continue
            r = subprocess.run(["git", "-C", ROOT, "cat-file", "-e", h + "^{commit}"],
                               capture_output=True)
            if r.returncode != 0:
                problems.append("%s: commit %s is not in the tree" % (doc, h))
    # Commit hashes a tracked file cites must be reachable from main, not merely present in the
    # object store: a hash only a backup or side branch reaches passes `cat-file` while being
    # useless to a reader of main, and that is how a push with stale citations once went green.
    # The reachability test lives in one place, scripts/check_commit_citations.py, over every
    # tracked text file rather than these docs alone.
    cited = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "check_commit_citations.py")])
    if cited.returncode != 0:
        problems.append("a cited commit hash is not reachable from main (listed above)")

    for p in problems:
        print("DEAD REFERENCE  " + p)
    print("links: %d problems" % len(problems))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(check())
