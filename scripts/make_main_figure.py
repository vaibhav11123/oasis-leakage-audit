#!/usr/bin/env python3
"""Figure 1: leakage inflation by metric, per model.

The figure the write-up turns on. For each model, the same subjects are scored
under both splits, so the inflation is a paired quantity and its interval comes
from resampling subjects and recomputing *both* cells on the same resample.

Input : data/predictions/subject_predictions.csv
Output: results/fig1_inflation_by_metric.png / .pdf
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import metrics as M  # noqa: E402

METRICS = [("accuracy", "Accuracy"), ("balanced_accuracy", "Balanced accuracy")]


def paired_inflation(df, model, metric, draws, seed):
    g = df[df["model"] == model]
    wide = g.pivot(index="subject_id", columns="split", values="y_pred")
    truth = g.drop_duplicates("subject_id").set_index("subject_id")["y_true"]
    wide = wide.join(truth).dropna()
    rng = np.random.default_rng(seed)
    fn = {"accuracy": M.accuracy, "balanced_accuracy": M.balanced_accuracy}[metric]
    point, boots = {}, []
    for split in ("slice_random", "patient_grouped"):
        point[split] = fn(wide["y_true"].to_numpy(), wide[split].to_numpy())
    y = wide["y_true"].to_numpy()
    a = wide["slice_random"].to_numpy()
    b = wide["patient_grouped"].to_numpy()
    # A class-averaged metric needs every class in every draw: an unstratified
    # draw omits both Moderate subjects 13 per cent of the time, and the metric
    # then averages over three classes. Accuracy keeps the unstratified draw.
    stratify = metric in M.CLASS_AVERAGED
    expected = M.present(y)
    for i in M._draws(rng, y, draws, stratify):
        if stratify:
            M._guard(M.present(y[i]), expected, metric)
        boots.append(fn(y[i], a[i]) - fn(y[i], b[i]))
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return point["slice_random"] - point["patient_grouped"], float(lo), float(hi), len(wide)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--predictions", action="append", default=None,
                    help="repeat for several sources; they are concatenated")
    ap.add_argument("--out", default="results")
    ap.add_argument("--draws", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=20261212)
    args = ap.parse_args()

    paths = args.predictions or ["data/predictions/subject_predictions.csv"]
    frames = []
    for pth in paths:
        path = Path(pth)
        if not path.exists():
            sys.exit(f"missing input: {path}\nSee docs/imported/data-inputs.md; the predictions are "
                     "not shipped.")
        frames.append(pd.read_csv(path))
    df = pd.concat(frames, ignore_index=True)
    df = df.drop_duplicates(["subject_id", "model", "split"], keep="last")
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    need = {"slice_random", "patient_grouped"}
    models = []
    for m in sorted(df["model"].unique()):
        have = set(df.loc[df["model"] == m, "split"].unique())
        if need <= have:
            models.append(m)
        else:
            print(f"skipping {m}: the inflation needs both arms, this file has "
                  f"{sorted(have)} (missing {sorted(need - have)})")
    if not models:
        sys.exit(
            "no model has both arms, so no inflation can be drawn. A second arm needs "
            "a second export, not a relabel of the first."
        )
    data = {m: {k: paired_inflation(df, m, k, args.draws, args.seed) for k, _ in METRICS}
            for m in models}

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(6.4, 3.2), dpi=200)
    width = 0.36
    xs = np.arange(len(models))
    colours = {"accuracy": "#9aa7b4", "balanced_accuracy": "#1f4e79"}
    for j, (key, label) in enumerate(METRICS):
        vals = [data[m][key][0] * 100 for m in models]
        errs = np.array([[(data[m][key][0] - data[m][key][1]) * 100,
                          (data[m][key][2] - data[m][key][0]) * 100] for m in models]).T
        ax.bar(xs + (j - 0.5) * width, vals, width, yerr=np.abs(errs), capsize=3,
               label=label, color=colours[key], edgecolor="black", linewidth=0.5)
    ax.axhline(0, color="black", linewidth=0.8)
    ax.set_xticks(xs)
    ax.set_xticklabels(models, fontsize=8)
    ax.set_ylabel("Inflation in points:\nslice-random minus patient-grouped", fontsize=7.5)
    ax.tick_params(labelsize=8)
    ax.legend(fontsize=8, frameon=False)
    all_models = sorted(df["model"].unique())
    title = ("The same contamination, two metrics"
             + (f" ({models[0]})" if len(models) == 1 else ", two model families"))
    ax.set_title(title, fontsize=9)
    skipped = [m for m in all_models if m not in models]
    print("models drawn:", models, "skipped:", skipped)
    if skipped:
        ax.text(0.01, -0.16, "omitted, predictions not retained for: "
                + ", ".join(skipped), transform=ax.transAxes, fontsize=6.5,
                color="#666666")
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(out / f"fig1_inflation_by_metric.{ext}")
    rows = []
    for m in models:
        for key, label in METRICS:
            point, lo, hi, n = data[m][key]
            rows.append({"model": m, "metric": label,
                         "inflation_points": round(point * 100, 1),
                         "lo": round(lo * 100, 1), "hi": round(hi * 100, 1), "n": n})
    print(pd.DataFrame(rows).to_string(index=False))
    print(f"\nwrote {out/'fig1_inflation_by_metric.png'}")


if __name__ == "__main__":
    main()
