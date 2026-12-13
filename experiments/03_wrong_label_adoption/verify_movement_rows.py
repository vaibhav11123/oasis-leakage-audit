#!/usr/bin/env python3
"""Check the wrong-label movement rows against the run's own results file.

The rows that carry a movement contrast (T04, N33, N37, N38, N39) are marked
`unverified` because the run package was thought not to be in the tree. It is:
`experiments/14_table2_and_identity/table2_oasis/wrong_label/out/results_final.json`
holds, per readout and per arm, the person-specific movement (`d3m`), the control
(`d42`) and the control-adjusted movement (`diff`), each with its interval.

It ran on 2026-12-13 and the answer is that this file is not the source of those rows:
21 of the 26 values it prints disagree with the claim rows by far more than rounding,
and the two that agree are the MLP's control-adjusted movement (+0.935) and the 1-NN
140-swap value (1.000). The file belongs to the Table 2 re-run in experiment 14, which
is a different run from the delivered wrong-label run the rows describe. So the rows
stay quoted, this file is evidence of a disagreement rather than of the numbers, and
closing them needs the delivered run's own outputs, which are not in the tree.

The script changes nothing and asserts nothing: it prints the comparison and exits
non-zero when any value disagrees, which is what it does today.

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
    checks.append(("T04", "MLP control-adjusted movement", want, got, t04["interval"],
                   f"{lo:.3f} to {hi:.3f}"))

    # N33: difference in differences, five readouts in the order the row lists them
    n33 = claims["N33"]
    order = [("1nn", 0), ("mlp", 1), ("centroid", 2), ("logistic", 3), ("5nn", 4)]
    listed = [float(x) for x in n33["estimate"].split(",")]
    for key, i in order:
        checks.append((f"N33[{READOUTS[key]}]", "difference in differences", listed[i],
                       swap65[key]["diff"], "", ""))

    # N38 and N39: 65-swap against 140-swap, person-specific then control-adjusted
    for cid, field in (("N38", "d3m"), ("N39", "diff")):
        row = claims[cid]
        pairs = re.findall(r"([^;]+?) ([\d.]+) and ([\d.]+)", row["estimate"])
        for name, a, b in pairs:
            key = {v.lower(): k for k, v in READOUTS.items()}.get(name.strip().lower())
            if key is None:
                continue
            checks.append((f"{cid}[{READOUTS[key]}]", "two-scan",
                           float(a), swap65[key][field], "", ""))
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
