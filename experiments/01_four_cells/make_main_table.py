#!/usr/bin/env python3
"""Table 1: the four cells, one row per (model, split, level).

Input : subject-level predictions (one row per subject per model per split) and,
        optionally, slice-level predictions for the image-level cells.
Output: results/table1_four_cells.csv, results/table1_four_cells.md,
        results/table1_mcnemar.csv

Subject-level intervals resample subjects. Image-level intervals also resample
subjects, pooling all of a resampled subject's slices, because 61 slices of one
person are not 61 observations.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from oasis_audit import metrics as M  # noqa: E402

REQUIRED = ["subject_id", "model", "split", "y_true", "y_pred"] + [
    f"p_{c}" for c in M.CLASSES
]
METRICS = ["accuracy", "balanced_accuracy", "macro_f1", "macro_auc_ovr"]


def load(paths) -> pd.DataFrame:
    frames = []
    for p in paths:
        path = Path(p)
        if not path.exists():
            sys.exit(f"missing input: {path}\n"
                     "See data/README.md; the predictions are not shipped with this "
                     "repository.")
        df = pd.read_csv(path)
        missing = [c for c in REQUIRED if c not in df.columns]
        if missing:
            sys.exit(f"{path} is missing columns: {missing}\nExpected: {REQUIRED}")
        bad = set(df["split"]) - {"slice_random", "patient_grouped"}
        if bad:
            sys.exit(f"unknown split labels in {path}: {sorted(bad)}")
        frames.append(df)
    df = pd.concat([f.assign(_src=Path(p).name) for f, p in zip(frames, paths)],
                   ignore_index=True)
    dup = df.duplicated(["subject_id", "model", "split"], keep=False)
    if dup.any():
        # Two sources can cover the same cell, e.g. a subject-score export and a
        # slice-level export aggregated to subjects. Later inputs win, but only
        # after the overlap is shown to agree, because a silent preference would
        # hide a disagreement between two files that claim the same thing.
        kept = df[~df.duplicated(["subject_id", "model", "split"], keep="last")]
        dropped = df[dup & ~df.index.isin(kept.index)]
        key = ["subject_id", "model", "split"]
        cmp = dropped.merge(kept, on=key, suffixes=("_drop", "_keep"))
        disagree = int((cmp["y_pred_drop"] != cmp["y_pred_keep"]).sum())
        print(f"overlap: {len(dropped)} rows appear in more than one input")
        for (m, sp), g in dropped.groupby(["model", "split"]):
            print(f"  {m} / {sp}: {len(g)} rows taken from the later input")
        if disagree:
            sys.exit(f"CONFLICT: {disagree} overlapping rows disagree on y_pred between "
                     "inputs; refusing to pick one")
        print("  overlapping rows agree on y_pred in every case")
        df = kept
    return df


def image_rows(slice_path: Path, draws: int, seed: int) -> list[dict]:
    sl = pd.read_csv(slice_path)
    rows = []
    for (model, split), g in sl.groupby(["model", "split"], sort=True):
        subjects = sorted(g["subject_id"].unique())
        tensor = M.confusion_by_subject(g, subjects)
        point = M.metrics_from_confusion(tensor.sum(axis=0))
        r = {"model": model, "split": split, "level": "image",
             "n_subjects": len(subjects), "n_units": int(len(g))}
        r.update(point)
        for m in ("accuracy", "balanced_accuracy", "macro_f1"):
            lo, hi = M.bootstrap_from_confusion(tensor, m, draws=draws, seed=seed)
            r[f"{m}_lo"], r[f"{m}_hi"] = lo, hi
        # Slice-level AUC is reported as a point estimate only: a clustered
        # interval needs a ranking recomputation per resample, and the claim
        # table makes no interval claim at image level.
        r["macro_auc_ovr"] = M.auc_ovr(g["y_true"].to_numpy(),
                                       g[[f"p_{c}" for c in M.CLASSES]].to_numpy(float))
        r["macro_auc_ovr_lo"] = float("nan")
        r["macro_auc_ovr_hi"] = float("nan")
        rows.append(r)
    return rows


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--predictions", action="append", default=None)
    ap.add_argument("--slices", default=None)
    ap.add_argument("--out", default="results")
    ap.add_argument("--draws", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=20261212)
    args = ap.parse_args()

    paths = args.predictions or ["data/predictions/subject_predictions.csv"]
    df = load(paths)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    rows = []
    for (model, split), cell in df.groupby(["model", "split"], sort=True):
        r = {"model": model, "split": split, "level": "subject",
             "n_subjects": int(len(cell)), "n_units": int(len(cell))}
        r.update(M.cell_metrics(cell))
        for m in METRICS:
            lo, hi = M.bootstrap_cell(cell, m, draws=args.draws, seed=args.seed)
            r[f"{m}_lo"], r[f"{m}_hi"] = lo, hi
        rows.append(r)

    if args.slices:
        if not Path(args.slices).exists():
            sys.exit(f"missing input: {args.slices}")
        rows.extend(image_rows(Path(args.slices), args.draws, args.seed))

    table = pd.DataFrame(rows).sort_values(["level", "model", "split"],
                                           ascending=[False, True, True])

    # Paired McNemar between the two splits, per model, on subjects in both arms.
    mcn = []
    for model, g in df.groupby("model"):
        wide = g.pivot(index="subject_id", columns="split", values="y_pred")
        truth = g.drop_duplicates("subject_id").set_index("subject_id")["y_true"]
        wide = wide.join(truth)
        if {"slice_random", "patient_grouped"} <= set(wide.columns):
            a = wide["slice_random"] == wide["y_true"]
            b = wide["patient_grouped"] == wide["y_true"]
            n1, n2, p = M.mcnemar_exact(a.to_numpy(), b.to_numpy())
            mcn.append({"model": model, "only_slice_random_correct": n1,
                        "only_patient_grouped_correct": n2, "p_exact": p,
                        "n_paired_subjects": int(len(wide))})
        else:
            mcn.append({"model": model, "only_slice_random_correct": None,
                        "only_patient_grouped_correct": None, "p_exact": None,
                        "n_paired_subjects": int(len(wide)),
                        "note": f"only {sorted(wide.columns.difference(['y_true']))} present"})

    table.to_csv(out / "table1_four_cells.csv", index=False)
    pd.DataFrame(mcn).to_csv(out / "table1_mcnemar.csv", index=False)

    def fmt(v):
        return "n/a" if pd.isna(v) else f"{v:.3f}"

    def cell(r, m):
        if pd.isna(r.get(f"{m}_lo")):
            return fmt(r[m])
        return f"{fmt(r[m])} [{fmt(r[f'{m}_lo'])}, {fmt(r[f'{m}_hi'])}]"

    lines = ["| level | model | split | n | accuracy | balanced acc. | macro F1 | AUC |",
             "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for _, r in table.iterrows():
        lines.append(f"| {r['level']} | {r['model']} | {r['split']} | {r['n_units']} | "
                     + " | ".join(cell(r, m) for m in METRICS) + " |")
    (out / "table1_four_cells.md").write_text("\n".join(lines) + "\n")

    print("\n".join(lines))
    for m in mcn:
        if m["p_exact"] is None:
            print(f"McNemar {m['model']}: not computable ({m.get('note')})")
        else:
            print(f"McNemar {m['model']}: {m['only_slice_random_correct']} vs "
                  f"{m['only_patient_grouped_correct']}, p={m['p_exact']:.3g}, "
                  f"n={m['n_paired_subjects']}")
    print(f"\nwrote {out/'table1_four_cells.csv'}")


if __name__ == "__main__":
    main()
