#!/usr/bin/env python3
"""Every number printed on a committed canvas must be carried by a claim row.

`check_coverage.py` reads the three write-ups. A canvas is the other place a number
reaches a reader, and nothing in the build reads a canvas: it is an image. This takes
the text layer of each committed canvas PDF, tokenises it the same way, and looks each
token up in the same row values `check_coverage.py` uses, so a canvas cannot print a
number the table does not carry.

Three things are not values and are not looked up:

- identifiers and dates, blanked by the same pattern the coverage check uses: a path,
  a seed written as a date, a grid size, a commit hash;
- a coordinate label. An axis tick is a position on a scale, not a measurement, so
  each canvas's ticks are listed in TICKS with that reason. A tick that moves when an
  axis changes belongs in that list; a number that came out of a run does not;
- numbers a canvas names in order not to claim them, listed in EXEMPT with the reason.

A canvas with no PDF here is a canvas with no text layer, and this check cannot read
it: `fig1_split_and_cells`, `fig2_sweep_accuracy` and `fig3_wrong_label` carry an SVG
whose text is drawn as glyph paths, and `fig_pos_curve`, `fig_pos_drift`,
`fig_mech_crossover` and `fig_mech_readout` are PNG only. They are named in
UNREADABLE so the gap is stated rather than implied.

    python3 scripts/check_figure_coverage.py            # exit 1 on any unbacked number
"""
from __future__ import annotations

import argparse
import csv
import glob
import importlib.util
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _coverage():
    """The write-up coverage check, imported so both use one rule and one tokeniser."""
    path = os.path.join(ROOT, "scripts", "check_coverage.py")
    spec = importlib.util.spec_from_file_location("check_coverage", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


COV = _coverage()

# A tick label is a coordinate, not a value. Each entry is (canvas, token, why).
TICKS = {
    ("fig_linear_slice_position.pdf", "0.050"): "y-axis tick",
    ("fig_linear_slice_position.pdf", "0.100"): "y-axis tick",
    ("fig_linear_slice_position.pdf", "0.125"): "y-axis tick",
    ("fig_linear_slice_position.pdf", "0.150"): "y-axis tick",
    ("fig_linear_slice_position.pdf", "0.175"): "y-axis tick",
    ("fig_linear_slice_position.pdf", "0.80"): "y-axis tick",
    ("fig_linear_slice_position.pdf", "110"): "x-axis tick, a slice position",
    ("fig_shortcut_baselines.pdf", "0.68"): "y-axis tick",
    ("fig_shortcut_baselines.pdf", "0.70"): "y-axis tick",
    ("fig_task2_removal.pdf", "100"): "x-axis tick, a stored slice index",
    ("fig_task2_removal.pdf", "110"): "x-axis tick, a stored slice index",
    ("fig_task2_removal.pdf", "120"): "x-axis tick, a stored slice index",
    ("fig_task2_removal.pdf", "130"): "x-axis tick, a stored slice index",
    ("fig_task2_removal.pdf", "140"): "x-axis tick, a stored slice index",
    ("fig_task2_removal.pdf", "142"): "the occlusion window's label, 126-142, printed on the canvas",
    ("fig_task2_removal.pdf", "150"): "x-axis tick, a stored slice index",
    ("fig_task2_removal.pdf", "160"): "x-axis tick, a stored slice index",
    ("fig_task2_removal.pdf", "0.0025"): "y-axis tick",
    ("fig_task2_removal.pdf", "0.0050"): "y-axis tick",
    ("fig_task2_removal.pdf", "0.0075"): "y-axis tick",
    ("fig_exposure_curve.pdf", "0"): "x-axis tick, exposure slices per evaluated patient",
    ("fig_exposure_curve.pdf", "1"): "x-axis tick, exposure slices per evaluated patient",
    ("fig_exposure_curve.pdf", "2"): "x-axis tick, exposure slices per evaluated patient",
    ("fig_exposure_curve.pdf", "4"): "x-axis tick, exposure slices per evaluated patient",
    ("fig_exposure_curve.pdf", "8"): "x-axis tick, exposure slices per evaluated patient",
    ("fig_exposure_curve.pdf", "10"): "y-axis tick, probability points",
    ("fig_exposure_curve.pdf", "20"): "y-axis tick, probability points",
    ("fig_exposure_curve.pdf", "30"): "y-axis tick, probability points",
    ("fig_exposure_curve.pdf", "0.0"): "y-axis tick, recall",
    ("fig_exposure_curve.pdf", "0.5"): "y-axis tick, recall",
    ("fig_exposure_curve.pdf", "1.0"): "y-axis tick, recall",
}

# A run package's name carries a date: cnn_cancellation_2026-12-12. The coverage check's
# identifier pattern needs a word boundary before the year, and an underscore is a word
# character, so the name is blanked here rather than in the shared pattern.
RUN_NAME = re.compile(r"\b\w+_\d{4}-\d{2}-\d{2}\b")

# Numbers a canvas prints in order not to claim them. Same rule as the write-up check:
# if a number is a claim it gets a row, so this stays empty unless a canvas disowns one.
EXEMPT: dict[tuple[str, str], str] = {}

UNREADABLE = (
    "fig1_split_and_cells", "fig2_sweep_accuracy", "fig3_wrong_label",
    "fig_pos_curve", "fig_pos_drift", "fig_mech_crossover", "fig_mech_readout",
)


def canvas_text(path: str) -> str:
    out = subprocess.run(["pdftotext", "-layout", path, "-"],
                         capture_output=True, text=True)
    if out.returncode != 0:
        raise SystemExit(f"pdftotext failed on {path}: {out.stderr.strip()}")
    return out.stdout


def have_numbers(table: str) -> set[str]:
    rows = list(csv.DictReader(open(table, encoding="utf-8")))
    blob = " ".join(" ".join(r.get(f, "") or "" for f in COV.VALUE_FIELDS) for r in rows)
    have = set(COV.norm(t) for t in COV.tokens(blob))
    have |= set(h.replace(",", "") for h in have)
    # A canvas writes a value to fewer places than the row does: 0.101 for 0.1012.
    for h in list(have):
        try:
            f = float(h)
        except ValueError:
            continue
        for places in (1, 2, 3):
            have.add(str(round(f, places)))
    return have


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--table", default=os.path.join(ROOT, "claims", "claim_table.csv"))
    ap.add_argument("--figures", default=os.path.join(ROOT, "docs", "figures"))
    a = ap.parse_args()
    if not shutil_which("pdftotext"):
        print("FAIL: pdftotext is not on the path; it is what reads a canvas (poppler-utils)")
        return 1
    have = have_numbers(a.table)
    canvases = sorted(glob.glob(os.path.join(a.figures, "*.pdf")))
    problems = []
    for path in canvases:
        name = os.path.basename(path)
        text = canvas_text(path)
        text = COV.IDENT.sub(lambda m: " " * len(m.group(0)), text)
        text = RUN_NAME.sub(lambda m: " " * len(m.group(0)), text)
        for token in COV.tokens(text, drop_citations=True):
            n = COV.norm(token)
            if n in have or n.replace(",", "") in have:
                continue
            if (name, token) in TICKS or (name, n) in TICKS:
                continue
            if (name, token) in EXEMPT or (name, n) in EXEMPT:
                continue
            problems.append((name, token))
    print(f"canvas coverage: {len(canvases)} canvas(es) read, "
          f"{len(TICKS)} tick label(s) and {len(EXEMPT)} exempt number(s) allowed by name, "
          f"{len(problems)} number(s) with no row")
    for name, token in problems:
        print(f"  MISSING {token} on {name}")
    if UNREADABLE:
        print("  no text layer, not read: " + ", ".join(UNREADABLE))
    return 1 if problems else 0


def shutil_which(prog: str) -> bool:
    return any(os.access(os.path.join(p, prog), os.X_OK)
               for p in os.environ.get("PATH", "").split(os.pathsep) if p)


if __name__ == "__main__":
    sys.exit(main())
