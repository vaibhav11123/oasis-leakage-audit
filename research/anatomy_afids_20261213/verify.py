#!/usr/bin/env python3
"""Check research/anatomy_afids_20261213 against its spec, and fail on any drift.

The declared values in spec.md are checked by probe_lib against outputs/anatomy_summary.json,
and every file under delivered/ must still match the sha256 pinned in config.json, so the
delivery cannot be edited in place.

The extra checks below assert the two things the value table cannot say: that the three CSVs
are the shape the page's denominators name, and that the two defects the probe records are
still the defects it recorded (P28's definition, and P37's contradiction).

    python3 research/anatomy_afids_20261213/verify.py    # exit 1 on any drift
"""
from __future__ import annotations

import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from probe_lib import run_verify  # noqa: E402


def rows(probe_dir, name):
    with open(os.path.join(probe_dir, "delivered", name), newline="",
              encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def shape(probe_dir, config):
    """The denominators the page names must be the row counts of the delivered files."""
    overlap = rows(probe_dir, "afids_overlap.csv")
    spread = rows(probe_dir, "afids_landmark_spread.csv")
    shift = rows(probe_dir, "head_placement_shift.csv")
    want = {"afids_overlap.csv": 30, "afids_landmark_spread.csv": 32,
            "head_placement_shift.csv": 327}
    got = {"afids_overlap.csv": len(overlap), "afids_landmark_spread.csv": len(spread),
           "head_placement_shift.csv": len(shift)}
    if got != want:
        raise ValueError("row counts %r, the page's denominators are %r" % (got, want))
    if sum(1 for r in overlap if r["in_export"] == "yes") != 27:
        raise ValueError("the overlap file no longer has 27 subjects in the export")
    if len({r["subject"] for r in shift}) != 327:
        raise ValueError("the placement file has repeated subjects")
    return "30 / 32 / 327 rows, 27 in the export"


def p28_definition(probe_dir, config):
    """58 and 26 are displacement from zero. From the mean they are 56 and 22."""
    import json
    with open(os.path.join(probe_dir, "outputs", "anatomy_summary.json"),
              encoding="utf-8") as fh:
        p = json.load(fh)["placement"]
    zero, centred = (round(p["share_ge9_indices"]), round(p["share_ge18_indices"])), \
                    (round(p["share_ge9_from_mean"]), round(p["share_ge18_from_mean"]))
    if zero != (58, 26) or centred != (56, 22):
        raise ValueError("shares moved: from zero %r, from the mean %r" % (zero, centred))
    return "from zero 58/26, from the mean 56/22"


def p37_contradiction(probe_dir, config):
    """Five of the 27 annotated subjects are among the 20 without a complete series."""
    import json
    with open(os.path.join(probe_dir, "outputs", "anatomy_summary.json"),
              encoding="utf-8") as fh:
        s = json.load(fh)["series"]
    if (s["incomplete_series"], s["annotated_incomplete"]) != (20, 5):
        raise ValueError("series counts moved: %r" % (s,))
    return "20 incomplete, 5 of them annotated"


def afids_release_intact(probe_dir, config):
    """The 138 annotation files match the manifest: in place if present, else fetched.

    The files are not redistributed with this repository. When they are absent the check
    clones the public release into a temporary directory and verifies all 138 hashes there.
    No network is a skip with the reason, not a failure: the per-file hashes stay pinned in
    config.json either way.
    """
    import hashlib
    import shutil
    import subprocess
    import tempfile

    base = os.path.join(probe_dir, "afids_release")
    manifest = os.path.join(base, "SHA256SUMS")
    if not os.path.exists(manifest):
        raise ValueError("no afids_release/SHA256SUMS")
    entries = []
    for line in open(manifest, encoding="utf-8"):
        want, _, rel = line.strip().partition("  ")
        entries.append((want, rel.lstrip("./")))
    if len(entries) != 138:
        raise ValueError("manifest lists %d files, expected 138" % len(entries))

    tmp = None
    if os.path.isdir(os.path.join(base, "derivatives")):
        root, where = base, "in place"
    else:
        release = config.get("external_release") or {}
        repo, commit = release.get("repo"), release.get("commit")
        if not repo or not commit:
            return ("skipped: not in the tree, and config.json records no repository to fetch "
                    "(%d per-file hashes pinned)" % len(entries))
        tmp = tempfile.mkdtemp(prefix="afids-oasis-")
        clone = os.path.join(tmp, "repo")
        env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
        try:
            subprocess.run(["git", "clone", "--quiet", repo, clone],
                           check=True, timeout=90, env=env, capture_output=True)
            subprocess.run(["git", "-C", clone, "checkout", "--quiet", commit],
                           check=True, timeout=60, env=env, capture_output=True)
        except Exception as exc:  # noqa: BLE001 - no network or no git is a skip, not a drift
            shutil.rmtree(tmp, ignore_errors=True)
            return ("skipped: not in the tree and not fetched (%s); %d per-file hashes stay "
                    "pinned in config.json" % (type(exc).__name__, len(entries)))
        root, where = clone, "fetched from %s at %s" % (repo, commit)

    try:
        for want, rel in entries:
            path = os.path.join(root, rel)
            if not os.path.exists(path):
                raise ValueError("missing annotation file %s" % rel)
            if hashlib.sha256(open(path, "rb").read()).hexdigest() != want:
                raise ValueError("annotation file changed: %s" % rel)
    finally:
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)
    return "%d files match the manifest (%s)" % (len(entries), where)


EXTRA = [
    ("the public AFIDs release matches its manifest", afids_release_intact),
    ("the delivered files have the row counts the page names", shape),
    ("P28's 58 and 26 are displacement from zero, not from the mean", p28_definition),
    ("P37's 'none of them annotated' is contradicted: 5 of the 20 are annotated",
     p37_contradiction),
]


if __name__ == "__main__":
    sys.exit(run_verify(HERE, EXTRA))
