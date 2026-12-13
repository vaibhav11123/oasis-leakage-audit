#!/usr/bin/env python3
"""Regenerate this probe's outputs, or recompute them from the delivered archive.

Two routes, and the second is the one a reader without the staged volumes can take:

    python3 research/path3_out/run.py --archive /path/to/oasis_path3_out_20261213.tar.gz
        takes the per-subject scores out of the delivered archive, checks them against the
        sha256 recorded in config.json, and recomputes the three effects and the reference
        distributions. Needs no data root.

    python3 research/path3_out/run.py --out /path/to/out
        runs the delivered path3.py against a staged data root, then the two recomputations.

The per-subject score file is not in this repository: it carries OASIS-1 subject ids with
per-subject decisions, so the archive is where those rows live. `make check` never runs this.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tarfile

HERE = os.path.dirname(os.path.abspath(__file__))
DELIVERED = os.path.join(HERE, "delivered")
SCORES = "scores_per_subject.csv"


def recorded_sha(probe_dir):
    """The sha256 the delivery recorded for the withheld score file."""
    with open(os.path.join(probe_dir, "config.json"), encoding="utf-8") as fh:
        config = json.load(fh)
    for rel, rec in (config.get("withheld") or {}).items():
        if rel.endswith(SCORES):
            return rec["sha256"]
    return None


def extract_scores(archive, out, want):
    with tarfile.open(archive) as tf:
        member = next((m for m in tf.getmembers()
                       if m.isfile() and os.path.basename(m.name) == SCORES), None)
        if member is None:
            sys.exit("%s holds no %s" % (archive, SCORES))
        data = tf.extractfile(member).read()
    digest = hashlib.sha256(data).hexdigest()
    if want and digest != want:
        sys.exit("%s carries %s with sha256 %s, and the delivery recorded %s"
                 % (archive, SCORES, digest, want))
    path = os.path.join(out, SCORES)
    with open(path, "wb") as fh:
        fh.write(data)
    return path, digest


def recompute(scores, out, env):
    steps = [
        ([sys.executable, os.path.join(DELIVERED, "recompute_from_scores.py"), scores], out),
        ([sys.executable, os.path.join(DELIVERED, "permutation_reference.py"), scores,
          os.path.join(out, "permutation_reference.json")], None),
    ]
    for cmd, cwd in steps:
        print("$ " + " ".join(cmd))
        rc = subprocess.call(cmd, env=env, cwd=cwd)
        if rc:
            return rc
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--archive", help="the delivered archive to take the scores from")
    ap.add_argument("--out", help="where to write, when re-running path3.py")
    a = ap.parse_args()

    if a.archive:
        out = os.path.abspath(a.out or os.path.join(HERE, "recomputed"))
        os.makedirs(out, exist_ok=True)
        want = recorded_sha(HERE)
        path, digest = extract_scores(a.archive, out, want)
        print("took %s from %s, sha256 %s%s"
              % (SCORES, a.archive, digest, ", as recorded" if want else ""))
        return recompute(path, out, dict(os.environ))

    if not a.out:
        sys.exit("give --archive to recompute from the delivered scores, or --out to re-run")
    root = os.environ.get("OASIS_AUDIT_DATA_ROOT", "")
    if not root or not os.path.isdir(root):
        sys.exit("OASIS_AUDIT_DATA_ROOT is not set to a staged data root")
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    env = dict(os.environ, OASIS_AUDIT_DATA_ROOT=os.path.abspath(root))
    print("$ " + " ".join([sys.executable, os.path.join(DELIVERED, "path3.py"), out]))
    rc = subprocess.call([sys.executable, os.path.join(DELIVERED, "path3.py"), out], env=env)
    if rc:
        return rc
    rc = recompute(os.path.join(out, SCORES), out, env)
    if rc:
        return rc
    print("\nCompare against delivered/. results.json will differ on the two corrected")
    print("intervals: path3.py writes the pre-correction draws, and the correction block")
    print("records exactly that. recomputed.json is the one that must match.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
