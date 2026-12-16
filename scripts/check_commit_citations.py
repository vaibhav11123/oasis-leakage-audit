#!/usr/bin/env python3
"""Every commit hash a tracked file cites must be reachable from the ref under review.

    python3 scripts/check_commit_citations.py            # REVIEW_REF defaults to main
    REVIEW_REF=main python3 scripts/check_commit_citations.py

Why this exists: a push once went green while the text it carried cited commits that only a backup
branch could reach. `git cat-file -e` answers "is this object present", which is not the question a
reader of the branch asks. The question is whether this branch can reach it, so the test is ancestry
from REVIEW_REF.

A token is treated as a commit citation when it resolves to a commit object at all; hashes of files
and data (sha256 of an array, of an export) do not resolve and are ignored. Only tracked text files
are scanned, because an untracked file is not part of what a reader receives.

One exemption, stated rather than hidden: the pre-rewrite hashes recorded by the 2026-12-16 identity
rewrite - the `commit_rewrite_*` blocks inside receipts and the old-to-new table in
`deploy/kaggle/cnn_refit_20261215/commit-rewrite-20261216.md` - name commits no branch reaches any
more, on purpose. Those blocks are stripped before scanning, so the mapping cannot hide a live
citation behind it.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REF = os.environ.get("REVIEW_REF", "main")
SUFFIXES = (".md", ".json", ".csv", ".py", ".txt", ".cff", ".yaml", ".yml")
TOKEN = re.compile(r"(?<![0-9A-Za-z])([0-9a-f]{7,40})(?![0-9A-Za-z])")


def git(*args, check=False):
    return subprocess.run(["git", "-C", str(ROOT)] + list(args), capture_output=True, text=True,
                          check=check)


def is_commit(tok):
    return git("cat-file", "-e", tok + "^{commit}").returncode == 0


def reachable(tok):
    return git("merge-base", "--is-ancestor", tok, REF).returncode == 0


def main():
    if git("rev-parse", "--verify", REF).returncode != 0:
        print("commit citations: %s does not resolve to a ref, so nothing can be shown reachable" % REF)
        return 1
    files = [f for f in git("ls-files").stdout.split("\n") if f.endswith(SUFFIXES)]
    problems, checked = [], 0
    for f in files:
        try:
            text = (ROOT / f).read_text(errors="ignore")
        except OSError:
            continue
        if "commit-rewrite-" in Path(f).name:
            continue                      # the old-to-new map exists to name unreachable commits
        if f.endswith(".json"):
            try:
                data = json.loads(text)
            except ValueError:
                data = None
            if isinstance(data, dict):
                for key in [k for k in data if k.startswith("commit_rewrite")]:
                    data.pop(key)
                text = json.dumps(data)
        toks = set()
        for m in TOKEN.finditer(text):
            before = text[m.start() - 1] if m.start() else ""
            if before in "._/-":
                continue                  # a token inside a filename (code_3331214.tar.gz), not a citation
            toks.add(m.group(1))
        for tok in sorted(toks):
            if not is_commit(tok):
                continue
            checked += 1
            if not reachable(tok):
                problems.append("%s cites %s, which %s cannot reach" % (f, tok, REF))
    for p in problems:
        print("UNREACHABLE CITATION  " + p)
    print("commit citations: %d file(s) scanned, %d commit citation(s) checked against %s, %d problem(s)"
          % (len(files), checked, REF, len(problems)))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
