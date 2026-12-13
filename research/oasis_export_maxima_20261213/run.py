#!/usr/bin/env python3
"""Recompute D22's per-slice intensity maxima from the Kaggle export.

D22 says: on the 183 JPEGs packed for the audited subject, the per-slice maxima run 221 to 255
with 11 to 13 of 61 slices pinned at 255. This reads the export the row names, takes the subject
the row measures, and recomputes exactly that.

    OASIS_ZIP=/path/to/imagesoasis.zip python3 research/oasis_export_maxima_20261213/run.py
    python3 research/oasis_export_maxima_20261213/run.py --zip ... --out /tmp/out

The export is 1.3 GB and is not in the tree; the path is taken from --zip, then OASIS_ZIP, then
$OASIS_AUDIT_DATA_ROOT/kaggle/imagesoasis.zip. Any file whose sha256 is not the pinned one is
refused, because a different archive is a different measurement.

No resampling, no re-encoding: each slice is decoded from its own bytes and its maximum taken
as decoded. Every slice in the population is measured, so there is no seed and no draw.

It also writes outputs/neighbour_scan.json, which asks whether the row's numbers are generic to
the export: the same readout over a fixed sample of other subjects. D22 does not name its
subject, so if most subjects produced 221 to 255 with 11 to 13 pinned slices the row would carry
no information about which subject it measured.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
PIN_KEY = "kaggle/imagesoasis.zip"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 22), b""):
            h.update(block)
    return h.hexdigest()


def resolve_zip(explicit, config):
    if explicit:
        return explicit
    if os.environ.get("OASIS_ZIP"):
        return os.environ["OASIS_ZIP"]
    root = os.environ.get("OASIS_AUDIT_DATA_ROOT") or os.path.join(
        os.path.expanduser("~"), "oasis-audit-data")
    return os.path.join(root, PIN_KEY)


def series_of(basename, subject):
    """OAS1_0354_MR1_mpr-1_100.jpg -> ('OAS1_0354_MR1_mpr-1', 100)."""
    stem = basename[:-4] if basename.lower().endswith(".jpg") else basename
    series, _, index = stem.rpartition("_")
    return series, int(index)


def summarise(volumes, series):
    """Aggregate over the named volumes, from their per-volume aggregates."""
    counts = {s: volumes[s]["count_at_255"] for s in series}
    return {
        "series": list(series),
        "n_jpegs": sum(volumes[s]["n_slices"] for s in series),
        "maxima_min": min(volumes[s]["maxima_min"] for s in series),
        "maxima_max": max(volumes[s]["maxima_max"] for s in series),
        "count_at_255_by_series": counts,
        "count_at_255_min": min(counts.values()),
        "count_at_255_max": max(counts.values()),
    }


SCAN_EVERY = 7
SCAN_LIMIT = 40


def read_maxima(z, names):
    """The per-slice maxima of a set of JPEG members, decoded from their own bytes."""
    import io

    import numpy as np
    from PIL import Image
    out = []
    for name in names:
        arr = np.asarray(Image.open(io.BytesIO(z.read(name))))
        out.append(int(arr.max()))
    return out


def scan(z, subject, jpegs):
    """The same readout over a fixed sample of other subjects, to test the row's specificity.

    The sample rule is fixed here so a reader can repeat it: subjects that hold at least three
    series, sorted by id, every seventh, the first forty, excluding the subject itself. Each is
    read over its first three series, which is the population D22's denominator implies.
    """
    by_subject = {}
    for name in jpegs:
        base = os.path.basename(name)
        parts = base.split("_")
        if len(parts) < 2:
            continue
        sid = parts[0] + "_" + parts[1]
        by_subject.setdefault(sid, {}).setdefault(base.rsplit("_", 1)[0], []).append(name)
    eligible = sorted(s for s, series in by_subject.items() if len(series) >= 3)
    sample = [s for s in eligible[::SCAN_EVERY] if s != subject][:SCAN_LIMIT]
    rows, exact = [], 0
    for sid in sample:
        keys = sorted(by_subject[sid])[:3]
        mins, counts = [], []
        for key in keys:
            values = read_maxima(z, by_subject[sid][key])
            mins.append(min(values))
            counts.append(sum(1 for v in values if v == 255))
        row = {
            "subject": sid,
            "series": len(keys),
            "maxima_min": min(mins),
            "count_at_255_min": min(counts),
            "count_at_255_max": max(counts),
        }
        row["reproduces_the_row"] = bool(
            row["maxima_min"] == 221 and row["count_at_255_min"] >= 11
            and row["count_at_255_max"] <= 13)
        exact += int(row["reproduces_the_row"])
        rows.append(row)
    return {
        "why": "D22 does not name its subject. This asks whether the row's numbers are generic "
               "to the export, by computing the same readout on other subjects.",
        "sample_rule": "subjects with at least three series, sorted by id, every %dth, the first "
                       "%d, excluding the subject itself; each read over its first three series"
                       % (SCAN_EVERY, SCAN_LIMIT),
        "eligible_subjects": len(eligible),
        "n_subjects_scanned": len(rows),
        "n_exact_matches": exact,
        "maxima_min_min": min(r["maxima_min"] for r in rows),
        "maxima_min_max": max(r["maxima_min"] for r in rows),
        "count_at_255_min_min": min(r["count_at_255_min"] for r in rows),
        "count_at_255_max_max": max(r["count_at_255_max"] for r in rows),
        "rows": rows,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--zip", default=None, help="path to the Kaggle export archive")
    ap.add_argument("--out", default=os.path.join(HERE, "outputs"))
    a = ap.parse_args()

    try:
        import numpy as np
        from PIL import Image
    except ImportError as exc:  # noqa: BLE001
        sys.exit("run.py needs numpy and pillow: %s" % exc)

    with open(os.path.join(HERE, "config.json"), encoding="utf-8") as fh:
        config = json.load(fh)
    subject = config["params"]["subject"]
    primary = config["params"]["primary_series"]
    want_hash = config["inputs"]["hashes"][PIN_KEY]
    want_bytes = config["inputs"]["bytes"]

    path = resolve_zip(a.zip, config)
    if not os.path.exists(path):
        sys.exit("no export at %s: pass --zip or set OASIS_ZIP" % path)
    size = os.path.getsize(path)
    if size != want_bytes:
        sys.exit("%s is %d bytes, the pinned export is %d" % (path, size, want_bytes))
    got = sha256(path)
    if got != want_hash:
        sys.exit("%s has sha256 %s, not the pinned %s" % (path, got, want_hash))

    volumes, identical, total = {}, 0, 0
    with zipfile.ZipFile(path) as z:
        for name in z.namelist():
            base = os.path.basename(name)
            if not base.lower().endswith(".jpg") or not base.startswith(subject + "_"):
                continue
            series, index = series_of(base, subject)
            arr = np.asarray(Image.open(io.BytesIO(z.read(name))))
            if arr.ndim == 3:
                same = bool((arr[:, :, 0] == arr[:, :, 1]).all()
                            and (arr[:, :, 1] == arr[:, :, 2]).all())
                identical += int(same)
            else:
                identical += 1
            vol = volumes.setdefault(series, {"maxima": [], "n_slices": 0})
            vol["maxima"].append([index, int(arr.max())])
            total += 1

    if not volumes:
        sys.exit("the archive holds no JPEG for %s: wrong export?" % subject)

    for series, vol in volumes.items():
        vol["maxima"].sort()
        values = [v for _i, v in vol["maxima"]]
        vol["n_slices"] = len(values)
        vol["index_min"] = vol["maxima"][0][0]
        vol["index_max"] = vol["maxima"][-1][0]
        vol["maxima_min"] = min(values)
        vol["maxima_max"] = max(values)
        vol["count_at_255"] = sum(1 for v in values if v == 255)
        # The per-slice maxima are computed and then dropped: docs/data-availability.md says
        # no data is in this repository and docs/image-analysis.md says no per-slice rows leave
        # the archive. D22 states a range and a count, and both survive as aggregates.
        del vol["maxima"]

    order = sorted(volumes)
    per_series = {s: int(s.rsplit("_", 1)[1].split("-")[1]) for s in order}
    named = {s: "mpr-%d" % per_series[s] for s in order}
    by_name = {named[s]: s for s in order}
    missing = [p for p in primary if p not in by_name]
    if missing:
        sys.exit("the archive has no %s for %s: found %s"
                 % (missing, subject, sorted(by_name)))
    primary_keys = [by_name[p] for p in primary]

    result = {
        "subject": {
            "id": subject,
            "series": len(order),
            "series_names": [named[s] for s in order],
            "slices_per_series": sorted({volumes[s]["n_slices"] for s in order}),
        },
        "input": {"archive": PIN_KEY, "sha256": got, "bytes": size},
        "slices_with_identical_rgb_channels": identical,
        "jpegs_total": total,
        "volumes": {named[s]: {k: v for k, v in volumes[s].items()} for s in order},
        "primary": summarise({named[s]: volumes[s] for s in order}, primary),
        "sensitivity_four_volumes": summarise(
            {named[s]: volumes[s] for s in order}, [named[s] for s in order]),
        "pinned_at_255_rule": "a slice whose maximum pixel value is exactly 255",
        "decode": "Pillow Image.open on the stored bytes, no resize, no re-encode",
        "per_slice_values_committed": False,
        "per_slice_values_note": "The 244 per-slice maxima are computed in memory and not "
                                 "written: this repository ships no per-slice rows and no "
                                 "image data. Every declared value is an aggregate over the "
                                 "61 slices of a volume, which is what D22 states.",
    }
    if len(result["subject"]["slices_per_series"]) == 1:
        result["subject"]["slices_per_series"] = result["subject"]["slices_per_series"][0]

    os.makedirs(a.out, exist_ok=True)
    out = os.path.join(a.out, "slice_maxima.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=1, sort_keys=True)
        fh.write("\n")

    with zipfile.ZipFile(path) as z:
        jpegs = [n for n in z.namelist()
                 if os.path.basename(n).lower().endswith(".jpg")]
        neighbour = scan(z, subject, jpegs)
    with open(os.path.join(a.out, "neighbour_scan.json"), "w", encoding="utf-8") as fh:
        json.dump(neighbour, fh, indent=1, sort_keys=True)
        fh.write("\n")

    p = result["primary"]
    print("%s: %d series of %s slices, %d JPEGs" % (
        subject, result["subject"]["series"], result["subject"]["slices_per_series"], total))
    print("primary %s: %d JPEGs, maxima %d to %d, pinned at 255 %s" % (
        p["series"], p["n_jpegs"], p["maxima_min"], p["maxima_max"],
        p["count_at_255_by_series"]))
    print("neighbour scan: %d subjects, %d reproduce the row"
          % (neighbour["n_subjects_scanned"], neighbour["n_exact_matches"]))
    print("wrote %s and %s" % (out, os.path.join(a.out, "neighbour_scan.json")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
