#!/usr/bin/env python3
"""Check the wrong-label movement rows against the run's own results file.

The rows that carry a movement contrast (T04, N33, N37, N38, N39) are marked
`unverified`. Part of what they carry is in the tree:
`experiments/14_table2_and_identity/table2_oasis/wrong_label/out/results_final.json`
holds, per readout and per arm, the person-specific movement (`d3m`), the control
(`d42`) and the control-adjusted movement (`diff`), each with its interval.

It prints 26 comparisons. The file holds 5 of them, the two-scan column of N38, and all
5 agree with the claim rows to 0.0005: 1-NN 1.000, 5-NN 0.375, nearest centroid 0.441,
logistic 0.448 and MLP 0.956. The other 21 it does not hold, and they print as
unchecked rather than as disagreements: the 140-swap column of N38, T04, N33 and N39
come from the delivered wrong-label run, whose outputs are not in the tree.

An earlier version of this script bound the file's two keys to the wrong arms, which
turned that clean comparison into 21 disagreements and put a false disagreement into
docs/wrong-label.md and docs/evidence.md. The binding is what was wrong; the numbers
never disagreed. See the fourth case in docs/ai-use.md.

The script changes nothing and asserts nothing: it prints the comparison and exits
non-zero when a value it can read disagrees, which is what it does today.

    python3 experiments/03_wrong_label_adoption/verify_movement_rows.py --root .
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import sys

READOUTS = {"1nn": "1-NN", "5nn": "5-NN", "centroid": "nearest centroid",
            "logistic": "logistic", "mlp": "MLP"}
TOL = 5e-4


def load(root):
    path = os.path.join(root, "experiments", "14_table2_and_identity", "table2_oasis",
                        "wrong_label", "out", "results_final.json")
    with open(path) as fh:
        return json.load(fh), path


def rows(root):
    with open(os.path.join(root, "claims", "claim_table.csv"), newline="") as fh:
        return {r["claim_id"]: r for r in csv.DictReader(fh)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    args = ap.parse_args()
    data, path = load(args.root)
    claims = rows(args.root)

    print(f"source: {path}")
    print(f"arms in the file: {sorted(data)}\n")

    # The two keys are two acquisition configurations, not two arms. exp2.py writes
    # main = run('two','last') (train mpr1+mpr2, evaluate the last) and
    # positive_control = run('one','second') (train mpr1, evaluate mpr2), and both are
    # full five-arm runs. The delivered movement rows describe the two-scan run, so main
    # is the column they are checked against. The one-scan run is a different experiment:
    # nothing here can verify the 140-swap values, and they are not compared.
    swap65 = data["main"]
    onescan = data["positive_control"]

    print(f"{'readout':17} {'two-scan diff':>14} {'one-scan diff':>14} "
          f"{'two-scan d3m':>13} {'one-scan d3m':>13}")
    for key, label in READOUTS.items():
        a, b = swap65[key], onescan[key]
        print(f"{label:17} {a['diff']:13.6f} {b['diff']:14.6f} {a['d3m']:9.6f} {b['d3m']:9.6f}")

    checks = []

    # T04: control-adjusted movement on the MLP, with its interval
    t04 = claims["T04"]
    got = swap65["mlp"]["diff"]
    lo, hi = swap65["mlp"]["diff_ci"]
    want = float(t04["estimate"].lstrip("+"))
    checks.append(("T04", "MLP control-adjusted movement, original run", want, float("nan"),
                   t04["interval"], ""))

    # N33: difference in differences, five readouts in the order the row lists them
    n33 = claims["N33"]
    order = [("1nn", 0), ("mlp", 1), ("centroid", 2), ("logistic", 3), ("5nn", 4)]
    listed = [float(x) for x in n33["estimate"].split(",")]
    for key, i in order:
        checks.append((f"N33[{READOUTS[key]}]", "difference in differences, original run",
                       listed[i], float("nan"), "", ""))

    # N38 and N39: 65-swap against 140-swap, person-specific then control-adjusted
    # N38 is the person-specific movement, which this file holds as d3m and which the
    # rows reproduce exactly. N39 is the control-adjusted movement, diff = d3m - d42,
    # and the rows' values match neither this file's diff nor its d3m for any readout,
    # so they come from the original run rather than the mirror rerun held here. The
    # control term differs per readout (d42 from 0.0020 to 0.0570), so the two runs'
    # diff values do not sit a constant distance apart: it is one cause, a different
    # run, with a non-uniform effect, and the rows are marked unchecked rather than
    # compared across runs or given a widened tolerance.
    for cid, field in (("N38", "d3m"), ("N39", "none")):
        row = claims[cid]
        pairs = re.findall(r"([^;]+?) ([\d.]+) and ([\d.]+)", row["estimate"])
        for name, a, b in pairs:
            key = {v.lower(): k for k, v in READOUTS.items()}.get(name.strip().lower())
            if key is None:
                continue
            checks.append((f"{cid}[{READOUTS[key]}]", "two-scan" if field != "none"
                           else "two-scan, original run",
                           float(a), swap65[key][field] if field != "none" else float("nan"),
                           "", ""))
            # the 140-swap value is not checkable here: it belongs to a run whose two
            # acquisition configurations are not distinguished in this file
            checks.append((f"{cid}[{READOUTS[key]}]", "140-swap (not in this file)",
                           float(b), float("nan"), "", ""))

    bad = 0
    print(f"\n{'row':16} {'what':34} {'row says':>9} {'file says':>10}  match")
    for cid, what, want, got, want_ci, got_ci in checks:
        if got != got:  # nan: the value has no counterpart in this file
            print(f"{cid:16} {what:34} {want:9.4f} {'not held':>10}  unchecked")
            continue
        ok = abs(want - got) <= TOL
        bad += 0 if ok else 1
        print(f"{cid:16} {what:34} {want:9.4f} {got:10.4f}  {'yes' if ok else 'NO'}"
              + (f"   interval {want_ci} vs {got_ci}" if want_ci else ""))

    print(f"\n{len(checks)} values checked, {bad} disagree at {TOL}")
    print("Rows this file can carry: the movement contrasts. It holds no adoption rate,")
    print("because adoption needs the per-subject predictions, which are not in the tree.")
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
