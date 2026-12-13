#!/usr/bin/env python3
"""Check research/oasis_export_maxima_20261213 against its spec, and fail on any drift.

The declared values are checked by probe_lib against outputs/slice_maxima.json. The extra
checks assert what the value table cannot say: that the population is the shape the row's
denominator implies, that the row's numbers are not an artefact of which three volumes were
packed, that D22 still reads the way this probe reproduces it, and that the claim patch carries
the same values and no stale copy of the row.

    python3 research/oasis_export_maxima_20261213/verify.py    # exit 1 on any drift
"""
from __future__ import annotations

import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.dirname(HERE))

from probe_lib import run_verify  # noqa: E402

OUT = os.path.join("outputs", "slice_maxima.json")
SCAN = os.path.join("outputs", "neighbour_scan.json")
PATCH = os.path.join("patches", "claim_rows.json")


def out(probe_dir):
    with open(os.path.join(probe_dir, OUT), encoding="utf-8") as fh:
        return json.load(fh)


def scan_out(probe_dir):
    with open(os.path.join(probe_dir, SCAN), encoding="utf-8") as fh:
        return json.load(fh)


def claim_row():
    with open(os.path.join(ROOT, "claims", "claim_table.csv"), newline="",
              encoding="utf-8") as fh:
        return {r["claim_id"]: r for r in csv.DictReader(fh)}


def population_shape(probe_dir, config):
    """Four series of 61 slices, every JPEG decoded with its three channels equal."""
    d = out(probe_dir)
    s = d["subject"]
    if s["series"] != 4 or s["slices_per_series"] != 61:
        raise ValueError("the export's shape changed: %r" % (s,))
    if d["jpegs_total"] != 244:
        raise ValueError("expected 244 JPEGs for the subject, found %r" % d["jpegs_total"])
    if d["slices_with_identical_rgb_channels"] != d["jpegs_total"]:
        raise ValueError("some slices are not grey-in-RGB, so the L conversion is not "
                         "equivalent to the array maximum: %r of %r"
                         % (d["slices_with_identical_rgb_channels"], d["jpegs_total"]))
    if d["input"]["sha256"] != config["inputs"]["hashes"]["kaggle/imagesoasis.zip"]:
        raise ValueError("the output was made from a different archive than config pins")
    for name, vol in d["volumes"].items():
        if vol["n_slices"] != 61:
            raise ValueError("%s has %d slices, not 61" % (name, vol["n_slices"]))
    return "4 series x 61 slices, 244 JPEGs, all grey-in-RGB"


def primary_is_three_of_four(probe_dir, config):
    """D22's 183 is three volumes, and the fourth does not move the row's statistic."""
    d = out(probe_dir)
    p, f = d["primary"], d["sensitivity_four_volumes"]
    if p["n_jpegs"] != 183:
        raise ValueError("primary population is %d JPEGs, the row says 183" % p["n_jpegs"])
    if f["n_jpegs"] != 244:
        raise ValueError("sensitivity population is %d JPEGs, expected 244" % f["n_jpegs"])
    for key in ("maxima_min", "maxima_max", "count_at_255_min", "count_at_255_max"):
        if p[key] != f[key]:
            raise ValueError("the fourth volume moves %s: primary %r, all four %r"
                             % (key, p[key], f[key]))
    return "221-255 and 11-13 hold on 183 and on 244"


def every_volume_inside_the_band(probe_dir, config):
    """No volume sits outside 11 to 13 pinned slices, and one volume carries the 221."""
    d = out(probe_dir)
    counts = {n: v["count_at_255"] for n, v in d["volumes"].items()}
    for name, c in counts.items():
        if not 11 <= c <= 13:
            raise ValueError("%s pins %d slices at 255, outside the row's 11 to 13"
                             % (name, c))
    mins = {n: v["maxima_min"] for n, v in d["volumes"].items()}
    if min(mins.values()) != 221:
        raise ValueError("the 221 no longer comes from a volume: %r" % (mins,))
    if any(v["maxima_max"] != 255 for v in d["volumes"].values()):
        raise ValueError("a volume no longer reaches 255: %r" % (mins,))
    return "counts %s, minima %s" % (counts, mins)


def d22_still_says_this(probe_dir, config):
    """The claim row this probe backs still asserts the numbers it reproduces."""
    d = out(probe_dir)
    row = claim_row()["D22"]
    p = d["primary"]
    token_range = "%d to %d" % (p["maxima_min"], p["maxima_max"])
    token_band = "%d to %d of %d" % (p["count_at_255_min"], p["count_at_255_max"],
                                     d["subject"]["slices_per_series"])
    for token in (token_range, token_band, "183"):
        if token not in row["estimate"] and token not in row["denominator"]:
            raise ValueError("D22 no longer carries %r: %r / %r"
                             % (token, row["estimate"], row["denominator"]))
    return "%s, %s, 183" % (token_range, token_band)


def patch_carries_the_same_row(probe_dir, config):
    """patches/claim_rows.json proposes D22 from this probe, and its other fields are current."""
    d = out(probe_dir)
    with open(os.path.join(ROOT, PATCH), encoding="utf-8") as fh:
        patch = json.load(fh)
    rows = [r for r in patch["rows"] if r["claim_id"] == "D22"]
    if len(rows) != 1:
        raise ValueError("the patch carries %d D22 rows" % len(rows))
    entry = rows[0]
    row = claim_row()["D22"]
    for field, value in entry["row"].items():
        if field in entry["changed"]:
            continue
        if row.get(field) != value:
            raise ValueError("the patch's untouched field %r is stale: %r against %r"
                             % (field, value, row.get(field)))
    want = "path:research/oasis_export_maxima_20261213/outputs/slice_maxima.json"
    if entry["changed"].get("provenance") != want:
        raise ValueError("the patch does not point D22 at %s" % want)
    if entry["changed"].get("checkable") != "yes":
        raise ValueError("the patch leaves D22 uncheckable")
    p = d["primary"]
    if entry["evidence"]["primary"]["maxima_min"] != p["maxima_min"]:
        raise ValueError("the patch's evidence disagrees with the outputs")
    return "D22 -> %s" % want


def the_row_is_not_generic(probe_dir, config):
    """No sampled subject reproduces the row, so the numbers identify the subject."""
    d = scan_out(probe_dir)
    if d["n_subjects_scanned"] != 40:
        raise ValueError("the sample is %d subjects, not 40" % d["n_subjects_scanned"])
    if d["n_exact_matches"] != 0:
        raise ValueError("%d of %d sampled subjects reproduce the row, so its numbers are "
                         "generic to the export and identify no subject"
                         % (d["n_exact_matches"], d["n_subjects_scanned"]))
    if not all("maxima" not in r for r in d["rows"]):
        raise ValueError("the scan carries per-slice values, which this repository does not ship")
    m = out(probe_dir)["primary"]
    if not (d["maxima_min_min"] > m["maxima_min"] or d["count_at_255_max_max"] < 13):
        raise ValueError("the sample's range overlaps the row's, so the split is not clean")
    return "0 of 40; sample minima %d to %d, counts %d to %d" % (
        d["maxima_min_min"], d["maxima_min_max"],
        d["count_at_255_min_min"], d["count_at_255_max_max"])


EXTRA = [
    ("the population is four series of 61, all grey-in-RGB", population_shape),
    ("183 is three of four volumes and the fourth does not move the statistic",
     primary_is_three_of_four),
    ("every volume sits inside the row's 11 to 13", every_volume_inside_the_band),
    ("D22 still asserts the numbers this probe reproduces", d22_still_says_this),
    ("the claim patch proposes D22 from this probe, with no stale field",
     patch_carries_the_same_row),
    ("the row's numbers are not what the export produces generically",
     the_row_is_not_generic),
]


if __name__ == "__main__":
    sys.exit(run_verify(HERE, EXTRA))
