#!/usr/bin/env python3
"""The cold refit of the converged linear run, as one unattended command.

    python3 research/linear_converged_20261215/refit.py --zip /path/to/imagesoasis.zip --work DIR

Runs the four stages in order and stops at the first disagreement:

  prep   research/linear_arm_rerun_20261214/run.py --stage prep  (manifest, both fold files, X16.npy)
  gate   the three reference hashes in results/score_replay.json must match what prep wrote
  fit    ten fits, max_iter 1000, tol 1e-4, no time cap that could truncate one
  check  all ten must report converged below the cap, with no convergence warning
  score  four cells, intervals, recalls and paired counts

Then compares cells and bootstrap against the committed results and writes results/refit_receipt.json.
A completed fit is not a converged fit; only `check` decides that, and this script refuses to score if
`check` fails.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
REF = os.path.join(HERE, "results", "score_replay.json")
RECEIPT = os.path.join(HERE, "results", "refit_receipt.json")


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def isolated_checkout(work):
    """A throwaway clone at the current head. The prep stage appends to a log inside its own probe
    directory, so running it in the working checkout dirties a tracked file and fails that probe's
    own verifier. An isolated clone keeps the checkout untouched."""
    path = os.path.join(work, "_checkout")
    if not os.path.isdir(path):
        subprocess.run(["git", "clone", "--quiet", "--local", REPO, path], check=True)
    return path


def run(cmd, log, cwd=REPO):
    t0 = time.time()
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    log.append({"command": " ".join(cmd), "exit": p.returncode, "seconds": round(time.time() - t0, 1),
                "tail": (p.stdout or "").strip().splitlines()[-3:]})
    return p.returncode, p.stdout + p.stderr


def walk(a, b, path=""):
    out = []
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                out.append({"path": path + "/" + k, "kind": "missing"})
            else:
                out += walk(a[k], b[k], path + "/" + k)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append({"path": path, "kind": "length"})
        else:
            for i, (x, y) in enumerate(zip(a, b)):
                out += walk(x, y, "%s[%d]" % (path, i))
    elif isinstance(a, (int, float)) and isinstance(b, (int, float)):
        if abs(float(a) - float(b)) > 1e-9:
            out.append({"path": path, "kind": "number", "fresh": a, "committed": b})
    elif a != b:
        out.append({"path": path, "kind": "value", "fresh": a, "committed": b})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--zip", default=os.environ.get("OASIS_ZIP"), required=False)
    ap.add_argument("--work", required=True)
    ap.add_argument("--max-iter", type=int, default=1000)
    ap.add_argument("--tol", type=float, default=1e-4)
    a = ap.parse_args()
    if not a.zip or not os.path.exists(a.zip):
        sys.exit("pass --zip or set OASIS_ZIP")
    work = os.path.abspath(a.work)
    state = os.path.join(work, "state1000")
    out = os.path.join(work, "results")
    log = []
    ref = json.load(open(REF, encoding="utf-8"))["inputs"]
    checkout = isolated_checkout(work)

    code, text = run([sys.executable, "research/linear_arm_rerun_20261214/run.py",
                      "--zip", a.zip, "--work", work, "--stage", "prep"], log, cwd=checkout)
    if code:
        print(text[-800:])
        sys.exit("prep failed")

    got = {"manifest/images.csv": sha(os.path.join(work, "manifest", "images.csv")),
           "manifest/splits/folds_patient_grouped.csv":
               sha(os.path.join(work, "manifest", "splits", "folds_patient_grouped.csv")),
           "manifest/splits/folds_slice_random.csv":
               sha(os.path.join(work, "manifest", "splits", "folds_slice_random.csv"))}
    bad = {k: (got[k], ref[k]) for k in got if got[k] != ref[k]}
    if bad:
        for k, (g, w) in bad.items():
            print("HASH MISMATCH %s: built %s, reference %s" % (k, g, w))
        sys.exit("stopping before any fit: the prepared inputs are not the reference inputs")

    code, text = run([sys.executable, "research/linear_converged_20261215/run.py", "fit",
                      "--work", work, "--state", state, "--max-iter", str(a.max_iter),
                      "--tol", str(a.tol), "--budget", "100000"], log, cwd=checkout)
    if code:
        print(text[-800:])
        sys.exit("fit failed")

    code, text = run([sys.executable, "research/linear_converged_20261215/run.py", "check",
                      "--state", state, "--max-iter", str(a.max_iter)], log, cwd=checkout)
    if code:
        print(text[-1200:])
        sys.exit("check failed: not every fit converged below the cap, so the run is not scorable")

    code, text = run([sys.executable, "research/linear_converged_20261215/score.py", "--work", work,
                      "--state", state, "--out", out], log, cwd=checkout)
    if code:
        print(text[-800:])
        sys.exit("score failed")

    diffs = {}
    for name in ("cells.json", "bootstrap.json", "coverage.json"):
        fresh = json.load(open(os.path.join(out, name), encoding="utf-8"))
        committed = json.load(open(os.path.join(HERE, "results", name), encoding="utf-8"))
        diffs[name] = walk(fresh, committed)

    probs = {os.path.basename(p): sha(os.path.join(state, p))
             for p in sorted(os.listdir(state)) if p.startswith("probs_")}
    prob_mismatch = {k: (v, ref.get("state1000/" + k)) for k, v in probs.items()
                     if ref.get("state1000/" + k) not in (None, v)}

    receipt = {
        "what": "cold refit of the converged linear run from an empty directory: prep, gate, ten fits, "
                "convergence check, score",
        "zip": {"path": a.zip, "sha256": sha(a.zip)},
        "work": work,
        "isolated_checkout": checkout,
        "prepared_input_hashes": got,
        "prepared_inputs_match_reference": not bad,
        "fits": {"arms": 2, "folds": 5, "max_iter": a.max_iter, "tol": a.tol,
                 "all_converged": True},
        "probs_sha256": probs,
        "probs_identical_to_bundle": not prob_mismatch,
        "probs_mismatch": prob_mismatch,
        "differences": {k: len(v) for k, v in diffs.items()},
        "first_differences": {k: v[:5] for k, v in diffs.items() if v},
        "commands": log,
        "claims": {"this_receipt": "training reproduces from the verified export in an empty directory",
                   "not_this_receipt": "that the original machine's wall-clock, memory or library versions "
                                       "were the same; only the numbers and the fitted probabilities are compared"},
    }
    json.dump(receipt, open(RECEIPT, "w", encoding="utf-8"), indent=1)
    print(json.dumps({k: receipt[k] for k in ("prepared_inputs_match_reference", "probs_identical_to_bundle",
                                              "differences")}, indent=1))
    print("receipt: %s" % RECEIPT)
    return 0 if all(not v for v in diffs.values()) and not prob_mismatch else 1


if __name__ == "__main__":
    sys.exit(main())
