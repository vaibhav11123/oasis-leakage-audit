#!/usr/bin/env python3
"""One command: unit tests, Table 1, Figure 1, provenance, claim check.

    python3 scripts/reproduce.py --predictions data/predictions/subject_predictions.csv

Exit status is 0 only if every step succeeded and, when --check-claims is on,
every checkable claim in claims/claim_table.csv matches the computed value
within --tol. That is the gate a reader should use to decide whether to believe
the README.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]


def run(cmd, soft=False):
    print("$ " + " ".join(cmd))
    r = subprocess.run(cmd, cwd=ROOT)
    if r.returncode != 0:
        if soft:
            print(f"STEP FAILED (continuing): {cmd[1]}")
            return False
        sys.exit(f"step failed: {cmd[0]}")
    return True


def check_claims(out: Path, tol: float) -> int:
    claims = pd.read_csv(ROOT / "claims" / "claim_table.csv")
    table = pd.read_csv(out / "table1_four_cells.csv")
    checkable = claims[claims["checkable"].astype(str).str.lower() == "yes"]
    if checkable.empty:
        print("no checkable claims")
        return 0
    bad = 0
    for _, c in checkable.iterrows():
        sel = ((table["model"] == c["model"]) & (table["split"] == c["split"])
               & (table["level"] == c["level"]))
        row = table[sel]
        if row.empty:
            print(f"NOT COMPUTABLE {c['claim_id']}: no {c['level']}-level rows for "
                  f"model={c['model']} split={c['split']}; the file carries "
                  f"{sorted(table['split'].unique())} at "
                  f"{sorted(table['level'].unique())} level")
            bad += 1
            continue
        got = float(row.iloc[0][c["metric"]])
        want = float(c["estimate"])
        ok = abs(got - want) <= tol
        print(f"{'OK  ' if ok else 'FAIL'} {c['claim_id']} {c['metric']}: "
              f"computed {got:.4f} claimed {want:.4f}")
        bad += 0 if ok else 1
    return bad


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--predictions",
                    default="data/predictions/subject_predictions.csv,"
                            "data/predictions/subject_from_slices.csv",
                    help="comma-separated; later files win on an overlap, after the "
                         "overlap is checked for agreement")
    ap.add_argument("--slices", default="data/predictions/slice_predictions.csv")
    ap.add_argument("--out", default="results")
    ap.add_argument("--seed", type=int, default=20261212)
    ap.add_argument("--draws", type=int, default=2000)
    ap.add_argument("--tol", type=float, default=5e-4)
    ap.add_argument("--check-claims", action="store_true")
    ap.add_argument("--skip-selftest", action="store_true")
    args = ap.parse_args()

    if not args.skip_selftest:
        run([sys.executable, "experiments/01_four_cells/selftest.py"])

    table_cmd = [sys.executable, "experiments/01_four_cells/make_main_table.py"]
    for p in str(args.predictions).split(","):
        table_cmd += ["--predictions", p]
    if args.slices:
        table_cmd += ["--slices", args.slices]
    table_cmd += ["--out", args.out, "--seed", str(args.seed), "--draws", str(args.draws)]
    run(table_cmd)

    # The claim audit runs before the figure on purpose: a figure that cannot be
    # drawn (one arm missing) must not stop a reader from seeing which claims the
    # data does and does not support.
    bad = 0
    if args.check_claims:
        bad = check_claims(Path(args.out), args.tol)

    fig_cmd = [sys.executable, "experiments/01_four_cells/make_main_figure.py"]
    for p in str(args.predictions).split(","):
        fig_cmd += ["--predictions", p]
    fig_cmd += ["--out", args.out, "--seed", str(args.seed), "--draws", str(args.draws)]
    ok_fig = run(fig_cmd, soft=True)

    prov = [("table1_four_cells", [f"{args.out}/table1_four_cells.csv"]),
            ("table1_mcnemar", [f"{args.out}/table1_mcnemar.csv"])]
    if ok_fig:
        prov.append(("fig1_inflation", [f"{args.out}/fig1_inflation_by_metric.png"]))
    for rid, outs in prov:
        run([sys.executable, "experiments/01_four_cells/record_provenance.py", "--result-id", rid,
             "--command", "python3 scripts/reproduce.py --predictions " + args.predictions,
             "--seed", str(args.seed), "--inputs", *args.predictions.split(","),
             "--outputs", *outs])

    if args.check_claims:
        if bad:
            sys.exit(f"{bad} checkable claim(s) not reproduced (see the rows above)")
        print("every checkable claim reproduces")
    if not ok_fig:
        sys.exit("figure not produced: see the message above")
    print("\ndone")


if __name__ == "__main__":
    main()
