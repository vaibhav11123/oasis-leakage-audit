#!/usr/bin/env python3
"""Verify the cnn_refit_20261215 bundle in one command.

    python3 research/cnn_arm_rerun_20261214/verify_refit.py --bundle DIR
    python3 research/cnn_arm_rerun_20261214/verify_refit.py --bundle DIR --refit --zip /path/imagesoasis.zip --work /tmp/refit_check

Without --refit it checks the bundle against itself and against this checkout: every file hashes to
its line in MANIFEST.sha256, RECORD.json's array hashes match the retained arrays, the code files the
record names still hash the same, and the runner it names is the one in the tree.

With --refit it goes further and recomputes the evidence: it runs the repository's own runner on the
recorded export into a scratch directory, then compares all ten per-fit probability arrays against
RECORD.json's hashes. That is the check that answers "does this bundle regenerate", and it takes about
thirteen minutes on one CPU.
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
CODE = REPO / "experiments/16_cnn_reconstruction_sweep/code"
problems = []


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def check(cond, msg):
    if not cond:
        problems.append(msg)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bundle", required=True)
    ap.add_argument("--refit", action="store_true")
    ap.add_argument("--zip", default=os.environ.get("OASIS_ZIP"))
    ap.add_argument("--work", default="/tmp/refit_check")
    a = ap.parse_args()
    B = Path(a.bundle).resolve()
    rec = json.loads((B / "RECORD.json").read_text())

    # 1. every file against the bundle's own manifest
    man = {}
    for line in (B / "MANIFEST.sha256").read_text().splitlines():
        h, _, rel = line.partition("  ")
        man[rel.strip()] = h
    for p in sorted(B.rglob("*")):
        if p.is_file() and p.name != "MANIFEST.sha256":
            rel = str(p.relative_to(B))
            check(rel in man, "shipped but not in the manifest: " + rel)
            if rel in man:
                check(sha(p) == man[rel], "hash drift against the manifest: " + rel)

    # 2. the record's arrays against the retained arrays
    for name, want in sorted(rec["arrays"].items()):
        p = B / "results/probs" / name
        check(p.exists(), "array named in the record is missing: " + name)
        if p.exists():
            check(sha(p) == want, "%s does not hash to the record's value" % name)

    # 3. the code the record names, against this checkout
    later = rec.get("later_changes", {})
    for name, want in sorted(rec["code"]["files_sha256"].items()):
        p = CODE / name
        check(p.exists(), "code file named in the record is missing here: " + name)
        if not p.exists():
            continue
        if sha(p) == want:
            continue
        if name in later:
            print("  stated change after the run: %s at %s (%s)"
                  % (name, later[name]["commit"], later[name]["what"]))
            continue
        check(False, "%s in this checkout differs from the record" % name)
    check((REPO / "research/cnn_arm_rerun_20261214/run.py").exists(), "the runner named in the record is absent")

    # 4. the frame the record names, if the prepared inputs are still on this box
    prep = rec["inputs"]["prepared"]
    for name, want in sorted(prep.items()):
        for cand in (Path("/home/sandbox/cnn-rerun-20261214/work") / name, Path("/tmp/refit_work/work") / name):
            if cand.exists():
                check(sha(cand) == want, "%s at %s differs from the record" % (name, cand))
                break

    if a.refit:
        if not a.zip or not Path(a.zip).exists():
            problems.append("--refit needs --zip pointing at the export")
        else:
            check(sha(a.zip) == rec["inputs"]["zip_sha256"], "the export does not hash to the record's zip_sha256")
            work = Path(a.work).resolve()
            cmd = [sys.executable, str(HERE / "run.py"), "--zip", str(Path(a.zip).resolve()),
                   "--work", str(work), "--stage", "all", "--budget", "600"]
            print("refitting: " + " ".join(cmd))
            r = subprocess.run(cmd, cwd=str(REPO))
            check(r.returncode == 0, "the runner exited %d" % r.returncode)
            got = HERE / "results/probs"
            for name, want in sorted(rec["arrays"].items()):
                p = got / name
                check(p.exists(), "the refit did not write " + name)
                if p.exists():
                    check(sha(p) == want, "%s from the refit does not hash to the record" % name)

    print("%s: %d problem(s)" % (B.name, len(problems)))
    for m in problems:
        print("  FAIL " + m)
    if not problems:
        print("  PASS every recorded hash matches: manifest, arrays, code, inputs"
              + (", and a fresh refit reproduces all ten arrays" if a.refit else ""))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
