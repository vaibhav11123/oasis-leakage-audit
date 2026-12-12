#!/usr/bin/env python3
"""Slice position: accuracy and decision sensitivity as a function of position in the volume.

Reads the delivered per-slice export (one row per slice per split) and reports, for each
slice position within a series:

  * slice-level accuracy, with the number of slices and subjects behind it, in both splits;
  * the paired difference between the splits, with a subject-level bootstrap interval;
  * the model's confidence at that position, as the top-1 minus top-2 probability;
  * a leave-one-position-out sensitivity: how much the subject-level decision margin moves
    when that position's slices are removed from the subject's average. This is a
    sensitivity of the delivered decisions, not a saliency or attribution map, and it is
    named that way everywhere it is reported.

Plus, per position band, the subject-level decision recomputed from that band alone, which
is what "which levels carry the signal" can be answered with on this export.

    python scripts/slice_position.py [--predictions PATH] [--out-dir PATH]

Outputs: runs/provenance/slice_position.json (the record the claim table points at),
results/slice_position.csv, results/slice_position_bands.csv,
results/fig_linear_slice_position.png/.pdf.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CLASSES = ["non_demented", "very_mild", "mild", "moderate"]
SPLITS = ("slice_random", "patient_grouped")
BOOTSTRAP = 2000
SEED = 20261212


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def bands_of(positions: list[int]) -> list[tuple[str, list[int]]]:
    """Eight contiguous bands covering the positions, last one short if need be."""
    out, n = [], len(positions)
    edges = [round(i * n / 8) for i in range(9)]
    for i in range(8):
        chunk = positions[edges[i]:edges[i + 1]]
        if chunk:
            out.append((f"{chunk[0]}-{chunk[-1]}", chunk))
    return out


def subject_bootstrap(values: np.ndarray, subjects: np.ndarray, rng, draws=BOOTSTRAP):
    """Percentile interval for the mean of per-subject values, resampling subjects."""
    uniq = np.unique(subjects)
    idx = {s: i for i, s in enumerate(uniq)}
    per_subject = np.zeros(len(uniq))
    counts = np.zeros(len(uniq))
    np.add.at(per_subject, [idx[s] for s in subjects], values)
    np.add.at(counts, [idx[s] for s in subjects], 1)
    per_subject = per_subject / np.maximum(counts, 1)
    means = np.empty(draws)
    for d in range(draws):
        take = rng.integers(0, len(uniq), len(uniq))
        means[d] = per_subject[take].mean()
    return float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--predictions", default=str(ROOT / "data/predictions/slice_predictions.csv"))
    ap.add_argument("--out-dir", default=str(ROOT))
    a = ap.parse_args()
    pred_path = Path(a.predictions)
    if not pred_path.exists():
        raise SystemExit(f"missing input: {pred_path}\nSee docs/imported/data-inputs.md; the per-slice export is not shipped.")
    out = Path(a.out_dir)
    (out / "runs/provenance").mkdir(parents=True, exist_ok=True)
    (out / "results").mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(pred_path)
    df["pos"] = df["slice_key"].str.split("|").str[2].astype(int)
    df["correct"] = (df["y_pred"] == df["y_true"]).astype(float)
    prob = df[[f"p_{c}" for c in CLASSES]].to_numpy()
    top2 = np.sort(prob, axis=1)[:, -2:]
    df["margin"] = top2[:, 1] - top2[:, 0]
    positions = sorted(df["pos"].unique())
    rng = np.random.default_rng(SEED)

    # ---- per position: accuracy, counts, confidence, paired difference -------------
    per_pos = {}
    for split in SPLITS:
        g = df[df["split"] == split]
        per_pos[split] = g.groupby("pos").agg(
            n_slices=("correct", "size"),
            n_subjects=("subject_id", "nunique"),
            accuracy=("correct", "mean"),
            margin=("margin", "mean"),
        ).reindex(positions)

    # One decision per subject and position: mean probabilities, then argmax.
    single = {}
    prob_cols = [f"p_{c}" for c in CLASSES]
    for split in SPLITS:
        grouped = df[df["split"] == split].groupby(["subject_id", "pos"])
        sub = grouped[prob_cols].mean().join(grouped["y_true"].first()).reset_index()
        pred = sub[prob_cols].to_numpy().argmax(1)
        sub["correct"] = (np.array(CLASSES)[pred] == sub["y_true"].to_numpy()).astype(float)
        single[split] = sub
    subj_acc = {split: sub.pivot(index="subject_id", columns="pos", values="correct")
                for split, sub in single.items()}

    rows = []
    for p in positions:
        a_ = subj_acc["slice_random"][p].dropna()
        b_ = subj_acc["patient_grouped"][p].dropna()
        common = a_.index.intersection(b_.index)
        d = (a_.loc[common] - b_.loc[common]).to_numpy()
        lo, hi = subject_bootstrap(d, common.to_numpy(), rng)
        rows.append({
            "position": p,
            "n_slices_random": int(per_pos["slice_random"].loc[p, "n_slices"]),
            "n_subjects_random": int(per_pos["slice_random"].loc[p, "n_subjects"]),
            "n_slices_grouped": int(per_pos["patient_grouped"].loc[p, "n_slices"]),
            "n_subjects_grouped": int(per_pos["patient_grouped"].loc[p, "n_subjects"]),
            "accuracy_random": round(float(per_pos["slice_random"].loc[p, "accuracy"]), 4),
            "accuracy_grouped": round(float(per_pos["patient_grouped"].loc[p, "accuracy"]), 4),
            "difference": float(d.mean()),
            "difference_lo": lo,
            "difference_hi": hi,
            "margin_random": round(float(per_pos["slice_random"].loc[p, "margin"]), 4),
            "margin_grouped": round(float(per_pos["patient_grouped"].loc[p, "margin"]), 4),
        })
    table = pd.DataFrame(rows)

    # ---- per position: the subject decision taken from that position alone --------
    for split, tag in (("slice_random", "random"), ("patient_grouped", "grouped")):
        accs, los, his = [], [], []
        for p in positions:
            sub = single[split][single[split]["pos"] == p]
            lo_, hi_ = subject_bootstrap(sub["correct"].to_numpy(), sub["subject_id"].to_numpy(), rng)
            accs.append(round(float(sub["correct"].mean()), 4))
            los.append(round(lo_, 4))
            his.append(round(hi_, 4))
        table[f"single_position_accuracy_{tag}"] = accs
        table[f"single_position_lo_{tag}"] = los
        table[f"single_position_hi_{tag}"] = his
    # The companion writer owns the canonical 17-column schema and serialization.
    writer = ROOT / "experiments/21_reconstructions/position_curve_61.py"
    subprocess.run([sys.executable, str(writer), "--slices", str(pred_path),
                    "--out", str(out / "results/slice_position.csv")], check=True)

    # ---- per band: subject-level decision from that band alone --------------------
    band_rows = []
    for label, chunk in bands_of(positions):
        rec = {"band": label, "n_positions": len(chunk)}
        for split in SPLITS:
            g = df[(df["split"] == split) & (df["pos"].isin(chunk))]
            sub = g.groupby("subject_id").agg(**{f"p_{c}": (f"p_{c}", "mean") for c in CLASSES},
                                              y_true=("y_true", "first"))
            pred = sub[[f"p_{c}" for c in CLASSES]].to_numpy().argmax(1)
            truth = sub["y_true"].to_numpy()
            correct = (np.array(CLASSES)[pred] == truth).astype(float)
            recalls = [correct[truth == c].mean() if (truth == c).any() else np.nan for c in CLASSES]
            lo, hi = subject_bootstrap(correct, sub.index.to_numpy(), rng)
            rec[f"accuracy_subject_{split}"] = round(float(correct.mean()), 4)
            rec[f"balanced_subject_{split}"] = round(float(np.nanmean(recalls)), 4)
            rec[f"accuracy_lo_subject_{split}"] = round(lo, 4)
            rec[f"accuracy_hi_subject_{split}"] = round(hi, 4)
            rec[f"n_slices_{split}"] = int(len(g))
        band_rows.append(rec)
    bands = pd.DataFrame(band_rows)
    bands.to_csv(out / "results/slice_position_bands.csv", index=False)

    # ---- leave-one-position-out sensitivity of the subject-level decision --------
    sensitivity = {}
    for split in SPLITS:
        g = df[df["split"] == split]
        per_subject = {s: grp for s, grp in g.groupby("subject_id")}
        deltas = {p: [] for p in positions}
        owners = {p: [] for p in positions}
        for s, grp in per_subject.items():
            probs = grp[[f"p_{c}" for c in CLASSES]].to_numpy()
            pos = grp["pos"].to_numpy()
            full = probs.mean(0)
            margin = np.sort(full)[-1] - np.sort(full)[-2]
            for p in np.unique(pos):
                keep = pos != p
                if keep.sum() == 0:
                    continue
                m = probs[keep].mean(0)
                deltas[p].append(margin - (np.sort(m)[-1] - np.sort(m)[-2]))
                owners[p].append(s)
        summary = []
        for p in positions:
            if not deltas[p]:
                continue
            d = np.array(deltas[p])
            lo, hi = subject_bootstrap(d, np.array(owners[p]), rng)
            summary.append({"position": p, "n_subjects": int(len(d)),
                            "mean_delta_margin": round(float(d.mean()), 4),
                            "lo": round(lo, 4), "hi": round(hi, 4)})
        sensitivity[split] = summary

    subprocess.run([sys.executable, str(ROOT / "scripts/plot_linear_slice_position.py"),
                    "--table", str(out / "results/slice_position.csv"),
                    "--output-prefix", str(out / "results/fig_linear_slice_position")],
                   check=True)

    # ---- provenance record -------------------------------------------------------
    try:
        commit = subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"],
                                         text=True).strip()
    except Exception:
        commit = None
    record = {
        "script": "scripts/slice_position.py",
        "script_sha256": sha256(Path(__file__)),
        "input": str(pred_path),
        "input_sha256": sha256(pred_path),
        "rows": int(len(df)),
        "splits": list(SPLITS),
        "positions": [int(positions[0]), int(positions[-1]), len(positions)],
        "slices_per_position": int(df.groupby(["split", "pos"]).size().min()),
        "subjects_per_position": int(df.groupby(["split", "pos"])["subject_id"].nunique().min()),
        "bootstrap_draws": BOOTSTRAP,
        "bootstrap_seed": SEED,
        "bootstrap_unit": "subject",
        "aggregation": "mean of per-slice probabilities within subject, argmax",
        "paired_difference": "paired subject-level correctness difference after averaging probabilities within position",
        "sensitivity_definition": ("change in the subject-level decision margin when that "
                                   "position's slices are removed from the subject's average; "
                                   "a sensitivity of the delivered decisions, not a saliency map"),
        "git_commit": commit,
        "written_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "per_position": rows,
        "per_band": band_rows,
        "leave_one_position_out": sensitivity,
    }
    def _clean(o):
        if isinstance(o, np.integer):
            return int(o)
        if isinstance(o, np.floating):
            return float(o)
        if isinstance(o, np.bool_):
            return bool(o)
        return str(o)

    (out / "runs/provenance/slice_position.json").write_text(
        json.dumps(record, indent=2, default=_clean) + "\n")

    print(f"positions {positions[0]}-{positions[-1]} ({len(positions)}), "
          f"{record['slices_per_position']} slices and {record['subjects_per_position']} subjects per split at each position")
    print(bands[["band", "accuracy_subject_slice_random", "accuracy_subject_patient_grouped",
                 "balanced_subject_slice_random", "balanced_subject_patient_grouped"]].to_string(index=False))
    for tag in ("random", "grouped"):
        col = f"single_position_accuracy_{tag}"
        print(f"{tag}: single-position subject accuracy {table[col].min():.3f} to "
              f"{table[col].max():.3f} (best at position "
              f"{int(table.loc[table[col].idxmax(), 'position'])})")
    lo = table.loc[table["difference"].idxmin()]
    hi = table.loc[table["difference"].idxmax()]
    print(f"difference range {lo['difference']:+.3f} (position {int(lo['position'])}) to "
          f"{hi['difference']:+.3f} (position {int(hi['position'])})")
    print(f"positions whose difference interval excludes zero: "
          f"{int(((table['difference_lo'] > 0) | (table['difference_hi'] < 0)).sum())} of {len(table)}")
    for split in SPLITS:
        top = sorted(sensitivity[split], key=lambda r: -abs(r["mean_delta_margin"]))[:5]
        print(f"{split}: largest |delta margin| at " +
              ", ".join(f"{r['position']} ({r['mean_delta_margin']:+.3f})" for r in top))
    print("wrote runs/provenance/slice_position.json, results/slice_position*.csv, results/fig_linear_slice_position.*")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
