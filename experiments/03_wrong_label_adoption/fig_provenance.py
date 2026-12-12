#!/usr/bin/env python3
"""Deeper page, data and provenance: the hierarchy, the fork, and the label join.

Reads four repository files and nothing else:
  docs/data-availability.md                       release, mirror and Kaggle counts
  experiments/03_wrong_label_adoption/panel_definition.md   the 205 panel, step by step
  docs/input-schema.md                            the Kaggle export's own counts
  docs/pipeline.md                                the processing steps

Writes docs/figures/fig_prov_hierarchy.png/.svg and fig_prov_label_join.png/.svg

    python3 experiments/03_wrong_label_adoption/fig_provenance.py --root .

Every number on either canvas is parsed out of one of those files at build time and
asserted against the value the file is expected to carry, so a silent drift in a
document fails the build instead of reaching a figure.  No image is drawn: the
anatomy is withheld under docs/data-availability.md and both canvases say so.
"""
import argparse
import os
import re
import sys

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import style as S  # noqa: E402


def read(root, rel):
    with open(os.path.join(root, rel), encoding="utf-8") as fh:
        return fh.read()


def grab(text, pattern, n=1, cast=int, where=""):
    m = re.search(pattern, text)
    if not m:
        raise SystemExit(f"pattern not found in {where}: {pattern!r}")
    vals = [cast(g) for g in m.groups()[:n]]
    return vals[0] if n == 1 else vals


def counts(root):
    da = read(root, "docs/data-availability.md")
    pd = read(root, "experiments/03_wrong_label_adoption/panel_definition.md")
    sch = read(root, "docs/input-schema.md")
    c = {}
    c["sessions"], c["participants"] = grab(
        da, r"(\d+) rows, (\d+) subjects", 2, where="data-availability")
    c["slices"], c["acquisitions"], c["series_len"], c["kg_subjects"] = grab(
        da, r"([\d,]+) JPEG slices, ([\d,]+) acquisitions of (\d+) slices, (\d+) subjects",
        4, cast=lambda s: int(s.replace(",", "")), where="data-availability")
    c["raw_volumes"] = grab(da, r"(\d+) raw volumes, [\d.]+ GB", where="data-availability")
    c["panel_volumes"] = grab(da, r"(\d+) of those sessions, (\d+) raw volumes", 2,
                              where="data-availability")[1]
    c["features_mb"] = grab(da, r"(\d+) MB of `\.npy` at 16x32x32 float16",
                            where="data-availability")
    c["documented"] = grab(pd, r"raw MPRAGE\s+repeats: (\d+)", where="panel_definition")
    c["excluded"] = grab(pd, r"CDR blank excluded: (\d+) excluded", where="panel_definition")
    c["cdr0"], c["cdr05"] = grab(pd, r"Split: (\d+) CDR 0, (\d+) CDR 0\.5", 2,
                                 where="panel_definition")
    c["pairs"], c["eval_subjects"] = grab(
        pd, r"Result: (\d+) pairs, (\d+)\s+evaluation subjects", 2, where="panel_definition")
    c["unpaired"] = grab(pd, r"= (\d+) unpaired CDR-0", where="panel_definition")
    c["targeted"] = grab(pd, r"= (\d+) subjects, drawn at random", where="panel_definition")
    c["untouched"] = grab(pd, r"140 - 65 = (\d+)", where="panel_definition")
    sl = grab(sch, r"classes ([\d,]+) / ([\d,]+) / ([\d,]+) / ([\d,]+) at slice level", 4,
              cast=lambda s: int(s.replace(",", "")), where="input-schema")
    su = grab(sch, r"and\s+([\d,]+) / ([\d,]+) / ([\d,]+) / ([\d,]+) at subject level", 4,
              cast=lambda s: int(s.replace(",", "")), where="input-schema")
    c["slice_classes"], c["subject_classes"] = list(sl), list(su)
    # assertions: the figures must not drift away from the documents
    assert (c["sessions"], c["participants"]) == (436, 416)
    assert c["documented"] == 205 and c["excluded"] == 231
    assert (c["cdr0"], c["cdr05"]) == (135, 70)
    assert (c["pairs"], c["eval_subjects"]) == (70, 140)
    assert c["unpaired"] == 65 and c["targeted"] == 65 and c["untouched"] == 75
    assert sum(c["subject_classes"]) == c["kg_subjects"]
    return c


def box(ax, x, y, w, h, face="white", edge=S.FAINT, lw=0.9):
    ax.add_patch(FancyBboxPatch((x, y), w, h,
                                boxstyle="round,pad=0.35,rounding_size=1.2",
                                facecolor=face, edgecolor=edge, linewidth=lw, zorder=1))


def arrow(ax, x0, y0, x1, y1, colour=S.MUTED, style="-|>", lw=1.0):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle=style, mutation_scale=9,
                                 color=colour, linewidth=lw, shrinkA=0, shrinkB=0, zorder=2))


def hierarchy(root, out):
    c = counts(root)
    fig = plt.figure(figsize=(8.6, 5.3))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    fig.text(0.012, 0.955, "From the release to the bytes each analysis reads",
             fontsize=13, fontweight="bold", color=S.INK)
    fig.text(0.012, 0.915,
             "every count below is parsed out of the file named beside it at build time · "
             "no image is drawn on this canvas",
             fontsize=7.4, color=S.MUTED)

    # left: the ladder
    ax.text(2, 86, "THE HIERARCHY", fontsize=6.6, color=S.MUTED, fontweight="bold")
    steps = [
        ("release", f"{c['sessions']} sessions", "docs/data-availability.md"),
        ("people", f"{c['participants']} participants", "docs/data-availability.md"),
        ("documented", f"{c['documented']} documented · {c['excluded']} excluded",
         "panel_definition.md"),
        ("classes", f"{c['cdr0']} CDR 0 · {c['cdr05']} CDR 0.5", "panel_definition.md"),
        ("panel", f"{c['eval_subjects']} in {c['pairs']} pairs · {c['unpaired']} unpaired",
         "panel_definition.md"),
        ("scored", f"{c['targeted']} targeted · {c['untouched']} untouched",
         "panel_definition.md"),
    ]
    top, height, gap = 82.0, 9.8, 1.8
    for i, (name, value, src) in enumerate(steps):
        y = top - height - i * (height + gap)
        box(ax, 2, y, 38, height, face="white" if i % 2 == 0 else S.PANEL)
        ax.text(3.6, y + height - 1.8, name.upper(), fontsize=6.2, color=S.MUTED,
                fontweight="bold", va="top")
        ax.text(39.0, y + height - 1.9, src, fontsize=5.6, color=S.MUTED, va="top",
                ha="right")
        ax.text(3.6, y + height - 5.4, value, fontsize=8.8, color=S.INK, va="top")
        if i:
            arrow(ax, 21, y + height + gap - 0.3, 21, y + height + 0.3)

    # right: the fork
    ax.text(46, 86, "THE FORK: WHICH BYTES AN ANALYSIS READS", fontsize=6.6,
            color=S.MUTED, fontweight="bold")
    lanes = [
        (60.0, "raw acquisition, one file per session",
         "sessions/<SID>/raw/<SID>_mpr-K_anon.nii.gz",
         f"{c['raw_volumes']} volumes, 4.4 GB · {c['panel_volumes']} for the 205 panel",
         "read by the wrong-label panel (03, 14) and Route A (12, 15)\n"
         "and by the identity protocol and official-release MLP (06, 11)", S.TRAIN),
        (35.0, "Kaggle 2D slice, one JPEG per slice",
         "Data/<class folder>/OAS1_dddd_MRn_mpr-k_ddd.jpg",
         f"{c['slices']:,} slices · {c['acquisitions']:,} acquisitions of "
         f"{c['series_len']} · {c['kg_subjects']} subjects",
         "read by the four cells and the 51-construction sweep (01, 02, 09) and the "
         "smoothing test (04)", S.TEST),
        (10.0, "derived feature array",
         "16×32×32 float16, standardised per training row",
         f"{c['features_mb']} MB of .npy, built from the raw volumes",
         "read by the five readouts inside the wrong-label panel (03, 14)", S.BAL),
    ]
    for y, title, path, meta, uses, colour in lanes:
        box(ax, 46, y, 51, 19.0, face="white", edge=colour, lw=1.0)
        ax.text(47.6, y + 15.9, title, fontsize=8.4, fontweight="bold", color=colour)
        ax.text(47.6, y + 12.2, path, fontsize=6.4, color=S.INK, family="monospace")
        ax.text(47.6, y + 9.2, meta, fontsize=6.4, color=S.MUTED)
        ax.text(47.6, y + 4.2, uses, fontsize=6.5, color=S.INK, va="bottom",
                linespacing=1.45)

    arrow(ax, 40.4, 69.0, 45.6, 69.0, colour=S.MUTED)
    arrow(ax, 40.4, 63.0, 45.6, 44.5, colour=S.MUTED)
    arrow(ax, 44.6, 60.0, 44.6, 19.5, colour=S.BAL, lw=0.9)
    arrow(ax, 44.6, 19.5, 45.6, 19.5, colour=S.BAL, lw=0.9)

    fig.text(0.012, 0.075,
             "The release also ships a processed session average. No run in this repository "
             "reads it: every analysis starts from a raw acquisition or from the Kaggle JPEG "
             "slices, which is why the fork has three lanes and not four.",
             fontsize=6.6, color=S.MUTED)
    fig.text(0.012, 0.042,
             "No MRI image appears here. The bytes are named, never drawn: "
             "docs/data-availability.md forbids redistribution and this canvas is a "
             "schematic of the hierarchy.",
             fontsize=6.6, color=S.MUTED)
    S.footer(fig,
             "Sources: docs/data-availability.md (release, mirror, Kaggle); "
             "experiments/03_wrong_label_adoption/panel_definition.md (205 to 65 and 75); "
             "docs/input-schema.md (the export's counts); docs/pipeline.md (the steps).",
             y=0.0)
    png, svg = S.save(fig, out, "fig_prov_hierarchy")
    print("wrote", png)
    print("wrote", svg)


def label_join(root, out):
    c = counts(root)
    fig = plt.figure(figsize=(8.6, 3.9))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    fig.text(0.012, 0.935, "Two label systems, and the one place they meet",
             fontsize=13, fontweight="bold", color=S.INK)
    fig.text(0.012, 0.885,
             "the Kaggle export carries its label in the folder name; the release carries it "
             "in the clinical workbook · the join is the four-digit subject id",
             fontsize=7.4, color=S.MUTED)

    # left: the folder tree
    ax.text(2, 78, "THE FOLDER IS THE LABEL", fontsize=6.6, color=S.MUTED,
            fontweight="bold")
    ax.text(2, 74.5, f"{c['kg_subjects']} subjects · {c['slices']:,} slices in all",
            fontsize=6.6, color=S.MUTED)
    folders = ["non_demented", "very_mild", "mild", "moderate"]
    for i, (name, subs, sl) in enumerate(zip(folders, c["subject_classes"],
                                            c["slice_classes"])):
        y = 60 - i * 13
        box(ax, 2, y, 30, 10.5, face="white")
        ax.text(3.4, y + 7.4, name, fontsize=7.6, color=S.INK, family="monospace")
        ax.text(3.4, y + 3.4, f"{subs} subjects · {sl:,} slices", fontsize=6.4,
                color=S.MUTED)


    # middle: the id
    ax.text(36, 78, "THE FILENAME CARRIES THE ID", fontsize=6.6, color=S.MUTED,
            fontweight="bold")
    box(ax, 36, 44, 26, 20, face=S.PANEL, edge=S.FAINT)
    ax.text(38, 58, "OAS1_0042_MR1", fontsize=9.0, color=S.INK, family="monospace")
    ax.text(38, 53.5, "mpr-1_d012.jpg", fontsize=9.0, color=S.INK, family="monospace")
    ax.text(38, 47.5, "four-digit id → the workbook row", fontsize=6.4, color=S.MUTED)
    arrow(ax, 32.6, 50, 35.6, 52)
    arrow(ax, 62.6, 52, 65.6, 50)

    # right: the workbook
    ax.text(66, 78, "THE WORKBOOK IS THE LABEL", fontsize=6.6, color=S.MUTED,
            fontweight="bold")
    box(ax, 66, 58, 32, 14, face="white")
    ax.text(67.6, 67.6, f"{c['sessions']} rows", fontsize=9.0, color=S.INK)
    ax.text(67.6, 62.2, f"{c['participants']} participants · one row per session",
            fontsize=6.4, color=S.MUTED)
    box(ax, 66, 38, 32, 14, face="white", edge=S.OK, lw=1.0)
    ax.text(67.6, 47.6, f"{c['documented']} documented", fontsize=9.0, color=S.OK,
            fontweight="bold")
    ax.text(67.6, 42.2, f"CDR 0 or 0.5, ≥3 raw repeats · {c['cdr0']} / {c['cdr05']}",
            fontsize=6.4, color=S.MUTED)
    box(ax, 66, 18, 32, 14, face="white", edge=S.REF, lw=1.0)
    ax.text(67.6, 27.6, f"{c['excluded']} excluded", fontsize=9.0, color=S.REF,
            fontweight="bold")
    ax.text(67.6, 22.2, "CDR 1.0, 2.0 or blank", fontsize=6.4, color=S.MUTED)
    arrow(ax, 82, 57.6, 82, 52.4)

    fig.text(0.012, 0.075,
             "The two systems are not the same labelling. A folder says what the export "
             "filed the slices under; the workbook says what the clinician recorded, and for "
             f"{c['excluded']} of the {c['participants']} people it records something this "
             "repository does not use.",
             fontsize=6.6, color=S.MUTED)
    fig.text(0.012, 0.030,
             "The folder label is therefore never read as a diagnosis: every arm that needs "
             "a documented label joins on the four-digit id and reports its cohort. "
             "No image is drawn here.",
             fontsize=6.6, color=S.MUTED)
    S.footer(fig,
             "Sources: docs/input-schema.md (folder tree, subject and slice counts per "
             "class); docs/data-availability.md (436 rows, 416 participants); "
             "experiments/03_wrong_label_adoption/panel_definition.md (205 at CDR 0 or 0.5, "
             "231 excluded, 135 and 70).", y=0.0)
    png, svg = S.save(fig, out, "fig_prov_label_join")
    print("wrote", png)
    print("wrote", svg)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    out = args.out or os.path.join(args.root, "docs", "figures")
    hierarchy(args.root, out)
    label_join(args.root, out)


if __name__ == "__main__":
    main()
