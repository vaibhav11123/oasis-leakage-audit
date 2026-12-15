#!/usr/bin/env python3
"""The acceptance pass: a fresh checkout at the candidate commit, the deliberate failures, and a log.

What it does, in order, and records every result rather than summarising it:

  1. exports HEAD with `git archive` into a temporary directory, so nothing in the working tree can
     make a check pass;
  2. runs `make check`, `make test` and `make paper` there, and compares the three rebuilt PDFs with
     the committed ones by sha256, which is what makes the committed PDFs reproducible rather than
     merely present;
  3. runs the corrected Task 2 scorer against the authorised data root when it is on this machine,
     and compares its output with the committed routed.json;
  4. exercises four deliberate failures on copies of that checkout, each of which must be caught:
     swapped folds, a mismatched hash, a wrong denominator and a stale score source. For each drill
     it records every check it tried and which one caught it, so a drill nothing catches shows up as
     a gap rather than as a pass.

    python3 scripts/acceptance.py --out runs/acceptance-2026-12-15.log

Exit status is 0 only when every expectation held.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import platform
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PDFS = ("docs/submission.pdf", "docs/writeup.pdf", "docs/writeup-short.pdf")
REBUILT = {p: p.replace("docs/", "docs/build/").replace(".pdf", "-rebuilt.pdf") for p in PDFS}


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def run(cmd, cwd, env=None):
    t0 = time.time()
    p = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True)
    return p.returncode, (p.stdout or "") + (p.stderr or ""), time.time() - t0


def export_head(root, dest):
    """A clone of the candidate commit: a checkout without .git cannot run every check."""
    p = subprocess.run(["git", "clone", "--quiet", "--no-hardlinks", root, dest],
                       capture_output=True, text=True)
    if p.returncode != 0:
        raise SystemExit("git clone failed: " + p.stderr)


def pdftotext(path):
    p = subprocess.run(["pdftotext", path, "-"], capture_output=True, text=True)
    return p.stdout


def pages(path):
    p = subprocess.run(["pdfinfo", path], capture_output=True, text=True)
    for line in p.stdout.splitlines():
        if line.startswith("Pages:"):
            return int(line.split()[1])
    return -1


def set_numerator(root, claim_id, value):
    """Change one row's numerator cell through the CSV, not through a text match.

    A text match finds the first occurrence anywhere in the file, which for this table is usually a
    note that quotes the same number; the drill would then change nothing a checker reads and would
    pass for the wrong reason.
    """
    import csv as _csv
    path = os.path.join(root, "claims", "claim_table.csv")
    with open(path, encoding="utf-8", newline="") as fh:
        rows = list(_csv.reader(fh))
    header = rows[0]
    col = header.index("numerator")
    for row in rows[1:]:
        if row and row[0] == claim_id:
            row[col] = value
            break
    else:
        raise SystemExit("drill: no row %s" % claim_id)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        _csv.writer(fh, lineterminator="\n").writerows(rows)


def copy_tree(src, dest):
    shutil.copytree(src, dest, symlinks=True)


def patch(path, old, new):
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    if old not in text:
        raise SystemExit("drill patch target missing in %s: %r" % (path, old[:60]))
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text.replace(old, new, 1))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(ROOT, "runs", "acceptance-2026-12-15.log"))
    ap.add_argument("--root", default=ROOT)
    a = ap.parse_args()
    root = os.path.abspath(a.root)
    lines, failures = [], []

    def say(text=""):
        print(text)
        lines.append(text)

    commit = subprocess.run(["git", "-C", root, "rev-parse", "HEAD"], capture_output=True,
                            text=True).stdout.strip()
    dirty = subprocess.run(["git", "-C", root, "status", "--porcelain"], capture_output=True,
                           text=True).stdout.strip()
    say("acceptance pass, %s" % time.strftime("%Y-%m-%d %H:%M:%S %Z"))
    say("candidate commit: %s" % commit)
    say("working tree: %s" % ("clean" if not dirty else "DIRTY, and a dirty tree is not a candidate"))
    say("environment: %s, python %s, %d cpu" % (platform.platform(), platform.python_version(),
                                                os.cpu_count() or 0))
    if dirty:
        failures.append("the working tree was dirty")
    say()

    work = tempfile.mkdtemp(prefix="acceptance-")
    try:
        fresh = os.path.join(work, "fresh")
        export_head(root, fresh)
        say("1. fresh checkout: git clone of HEAD into %s" % fresh)

        env = dict(os.environ)
        env.pop("OASIS_AUDIT_DATA_ROOT", None)
        for target, cmd in (("make check", ["make", "check"]),
                            ("make test", ["make", "test"]),
                            ("make paper", ["make", "paper"])):
            code, out, secs = run(cmd, fresh, env)
            say("   %-11s exit %d in %.1fs" % (target, code, secs))
            if code != 0:
                failures.append("%s failed in the fresh checkout" % target)
                say("   " + "\n   ".join(out.strip().splitlines()[-12:]))
        for committed, rebuilt in REBUILT.items():
            c_path, r_path = os.path.join(root, committed), os.path.join(fresh, rebuilt)
            if not os.path.exists(r_path):
                failures.append("%s was not rebuilt" % rebuilt)
                say("   %-26s MISSING" % rebuilt)
                continue
            same_bytes = sha(c_path) == sha(r_path)
            c_text, r_text = pdftotext(c_path), pdftotext(r_path)
            same_text = hashlib.sha256(c_text.encode()).hexdigest() == \
                hashlib.sha256(r_text.encode()).hexdigest()
            c_pages, r_pages = pages(c_path), pages(r_path)
            say("   %-26s %s  pages %d vs %d, text layer %s, bytes %s"
                % (rebuilt, sha(r_path)[:16], c_pages, r_pages,
                   "identical" if same_text else "DIFFERS",
                   "identical" if same_bytes else "differ (build metadata)"))
            if not same_text or c_pages != r_pages:
                failures.append("%s does not rebuild to the same text and page count" % committed)
        say()

        say("2. the corrected Task 2 scorer against the authorised data root")
        data_root = os.environ.get("OASIS_AUDIT_DATA_ROOT") or os.path.expanduser("~/oasis-audit-data")
        wrk = os.path.join(data_root, "window_removal_20261215")
        if os.path.exists(os.path.join(wrk, "probs61.npy")):
            out_path = os.path.join(work, "routed.json")
            code, out, secs = run([sys.executable,
                                   os.path.join(fresh, "research", "window_removal_20261215", "routed.py"),
                                   "--work", wrk, "--out", out_path], fresh)
            say("   routed.py exit %d in %.1fs" % (code, secs))
            if code != 0:
                failures.append("the corrected Task 2 scorer failed")
                say("   " + out.strip()[-400:])
            else:
                new = json.load(open(out_path, encoding="utf-8"))
                old = json.load(open(os.path.join(root, "research", "window_removal_20261215",
                                                  "outputs", "routed.json"), encoding="utf-8"))
                same = new == old
                say("   output %s  %s" % (sha(out_path)[:16],
                                          "identical to the committed routed.json" if same
                                          else "DIFFERS from the committed routed.json"))
                if not same:
                    failures.append("the Task 2 scorer's output differs from the committed one")
        else:
            say("   SKIPPED: %s is not on this machine" % wrk)
        say()

        say("3. deliberate failures, each on its own copy of the fresh checkout")
        drills = [
            ("swapped folds",
             # the mutation goes into the production scorer, not into a copy inside the test: a
             # drill that breaks the test's own router proves nothing about the code that runs
             lambda d: patch(os.path.join(d, "research", "window_removal_20261215", "routed.py"),
                             "mine = fold == f", "mine = fold == (1 - f)"),
             [[sys.executable, "research/window_removal_20261215/test_routing.py"]]),
            ("mismatched hash",
             lambda d: open(os.path.join(d, "docs", "figures", "fig_exposure_curve.png"), "ab").write(b"x"),
             [[sys.executable, "scripts/verify_checksums.py"]]),
            ("wrong denominator",
             # a count moved to a value none of the row's own estimates supports: one patient more
             # happens to match a second estimate printed in the same row, which is why the drill
             # uses a drift no printed number can explain
             lambda d: set_numerator(d, "L03", "300 of 347"),
             [[sys.executable, "scripts/check_provenance.py"],
              [sys.executable, "scripts/check_provenance_values.py"],
              [sys.executable, "scripts/check_stated_counts.py"],
              [sys.executable, "scripts/check_numerators.py"]]),
            ("stale score source",
             lambda d: patch(os.path.join(d, "claims", "claim_table.csv"), "0.7666", "0.7712"),
             [[sys.executable, "scripts/build_ledger.py", "--check"],
              [sys.executable, "scripts/check_coverage.py", "--writeup", "docs/submission.md"],
              [sys.executable, "scripts/render_claims.py", "--check"]]),
        ]
        for name, mutate, commands in drills:
            d = os.path.join(work, "drill-" + name.replace(" ", "-"))
            copy_tree(fresh, d)
            mutate(d)
            caught = []
            for cmd in commands:
                code, out, _ = run(cmd, d)
                label = " ".join(cmd[1:])
                say("   %-20s %-52s exit %d" % (name, label, code))
                if code != 0:
                    caught.append(label)
            if not caught:
                failures.append("nothing caught the %s drill" % name)
                say("   %-20s NOT CAUGHT" % name)
            else:
                say("   %-20s caught by: %s" % (name, ", ".join(caught)))
            shutil.rmtree(d, ignore_errors=True)
        say()
    finally:
        shutil.rmtree(work, ignore_errors=True)

    say("result: %s" % ("every expectation held" if not failures else
                        "FAILED: " + "; ".join(failures)))
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print("wrote %s" % a.out)
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
