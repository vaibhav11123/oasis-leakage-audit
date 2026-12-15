#!/usr/bin/env python3
"""Verify that every shipped file matches runs/checksums.sha256.

The manifest covers shipped files only. The per-run manifests that arrived inside two
run folders (experiments/06_identity_205_and_audit/out/*.sha256 and
experiments/07_dallas/checksums.sha256) name derived arrays and per-subject files that
are deliberately not shipped; they are provenance, not a checkable manifest, and are
not read here.

Derived arrays (`.npy`, `.npz`) are not shipped and are not hashed: they are rebuilt by the code
that produced them, and a manifest that names them fails in any clone that has not run that code.

docs/writeup.pdf and docs/writeup-short.pdf are the built copies that ship, but they are
left out of the manifest for the same reason as any build product: they are regenerated from
their markdown by docs/build.py, not edited, and a hash on a regenerated file would fail for
anyone who rebuilds. The HTML that build.py writes on the way is not shipped at all, and the
local rebuild `make paper` writes its PDFs to docs/build/, which is not shipped either, so a
rebuild in one clone can never make another clone's check fail.

    python3 scripts/verify_checksums.py            # verify; exit 1 on any problem
    python3 scripts/verify_checksums.py --write    # rewrite the manifest
"""
import argparse
import hashlib
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = os.path.join(ROOT, "runs", "checksums.sha256")
SKIP_DIRS = {".git", ".venv", "results", "__pycache__"}
SKIP_FILES = {"checksums.sha256", "writeup.pdf", "writeup-short.pdf",
              "writeup.html", "writeup-short.html", "predictions.csv"}
SKIP_PREFIXES = ("docs/build/",)
# Reviewed aggregate artifact; other files under results/ are still ignored.
REQUIRED_AGGREGATES = ("results/slice_position.csv", "results/slice_position.NOTES.md",
                       "results/slice_position_bands.csv")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def shipped():
    """The files that ship, as git defines that.

    Walking the tree counted files the repository deliberately does not carry, such as a run's
    outputs/ folder in the private data root, so the manifest named files a fresh checkout cannot
    have and every clone failed its own check. When git is present the manifest is exactly the
    tracked set plus the reviewed aggregates; without git it falls back to the walk below.
    """
    out = list(REQUIRED_AGGREGATES)
    if os.path.isdir(os.path.join(ROOT, ".git")):
        import subprocess
        proc = subprocess.run(["git", "-C", ROOT, "ls-files", "-z"],
                              capture_output=True, text=True)
        if proc.returncode == 0:
            for rel in proc.stdout.split("\0"):
                if not rel:
                    continue
                name = os.path.basename(rel)
                if name in SKIP_FILES or name.endswith((".pyc", ".npy", ".npz")):
                    continue
                if rel.startswith(SKIP_PREFIXES):
                    continue
                out.append(rel)
            return sorted(set(out))
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for name in sorted(files):
            if name in SKIP_FILES or name.endswith((".pyc", ".npy", ".npz")):
                continue
            rel = os.path.relpath(os.path.join(base, name), ROOT)
            if rel.startswith(SKIP_PREFIXES):
                continue
            out.append(rel)
    return sorted(out)


def write():
    lines = ["%s  %s" % (sha256(os.path.join(ROOT, rel)), rel) for rel in shipped()]
    with open(MANIFEST, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    print("wrote runs/checksums.sha256: %d files" % len(lines))


def verify():
    if not os.path.exists(MANIFEST):
        sys.exit("no manifest at runs/checksums.sha256: run make checksums")
    listed, bad, missing, ok = set(), [], [], 0
    with open(MANIFEST, encoding="utf-8") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if not line.strip():
                continue
            digest, _, rel = line.partition("  ")
            listed.add(rel)
            path = os.path.join(ROOT, rel)
            if not os.path.exists(path):
                missing.append(rel)
            elif sha256(path) == digest:
                ok += 1
            else:
                bad.append(rel)
    unlisted = [rel for rel in shipped() if rel not in listed]
    for rel in bad:
        print("MISMATCH      " + rel)
    for rel in missing:
        print("MISSING       " + rel)
    for rel in unlisted:
        print("NOT IN MANIFEST " + rel)
    problems = len(bad) + len(missing) + len(unlisted)
    print("checksums: %d files verified, %d problems" % (ok, problems))
    if problems:
        print("fix by running make checksums if the change is intended")
        return 1
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true", help="rewrite the manifest")
    a = ap.parse_args()
    if a.write:
        write()
        return 0
    return verify()


if __name__ == "__main__":
    sys.exit(main())
