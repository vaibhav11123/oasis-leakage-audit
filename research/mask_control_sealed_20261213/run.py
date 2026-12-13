#!/usr/bin/env python3
"""Re-execute the sealed mask-only control from the 258-feature dump.

    FEAT258=~/oasis-audit-data/feat258_compact.npz python3 run.py

The dump is not shipped: it is the 258-feature matrix, a row per slice with its subject, and it
was lost with the overnight build (docs/claims.md records that loss). This wrapper checks the
pinned sha256 and the label table, then runs sealed_probe.py, the script that produced
results/sealed_out.json. Without the dump it stops with that message rather than pretending.
"""
from __future__ import annotations

import hashlib
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DUMP_SHA = "24bdf5b28e7e253e601ea0795ae805add0b10002d286da4fd482c3a719f3c1df"
LABELS_SHA = "52808ba3c02ddf944f186bfdcd28c8a0129ef4960801ba81e151f809f7068aa2"


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main():
    dump = os.environ.get("FEAT258", os.path.expanduser("~/oasis-audit-data/feat258_compact.npz"))
    labels = os.environ.get("CLASS_BY_SUBJECT", os.path.expanduser("~/oasis-audit-data/class_by_subject.csv"))
    for path, want, what in ((dump, DUMP_SHA, "the 258-feature dump"), (labels, LABELS_SHA, "the label table")):
        if not os.path.exists(path):
            sys.exit("missing input: %s (%s). It is not shipped; see this probe's README." % (path, what))
        if sha(path) != want:
            sys.exit("%s does not match its pinned sha256" % path)
    sys.exit(subprocess.run([sys.executable, os.path.join(HERE, "sealed_probe.py"),
                             "--features", dump, "--labels", labels],
                            cwd=HERE).returncode)


if __name__ == "__main__":
    main()
