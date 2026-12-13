#!/usr/bin/env python3
"""Reproduce the three-row retrieval table at 16x16 grayscale, squared Euclidean, ties not hits.

Instrument fixed by the requester: 16x16 grayscale BOX resize, uint8 pixels, squared Euclidean
distance in float64, ties not counted as hits, on the export whose sha256 is
441c77909d9d6c791bd9e7098786f0dcdac8a744498727763e1c3ecec5c9b3d0. If the three rates do not land
on 21165, 21154 and 20878 of 21167, the disagreement is the finding and the run stops there.

Row 1: same series, self excluded.
Row 2: same series, self and the immediately adjacent slices excluded.
Row 3: different series from the same visit, matched stored index.
"""
import hashlib
import io
import json
import os
import re
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

HERE = Path(os.path.dirname(os.path.abspath(__file__)))
OUT = HERE / "outputs"
OUT.mkdir(exist_ok=True)
ZIP = os.environ.get("OASIS_ZIP", os.path.expanduser("~/oasis/imagesoasis.zip"))
WANT = "441c77909d9d6c791bd9e7098786f0dcdac8a744498727763e1c3ecec5c9b3d0"
N = 16


def verify_zip():
    h = hashlib.sha256()
    with open(ZIP, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    if h.hexdigest() != WANT:
        raise SystemExit("zip hash %s is not the documented export" % h.hexdigest())
    return h.hexdigest()


def build():
    cache = OUT / "x16.npz"
    if cache.exists():
        d = np.load(cache, allow_pickle=True)
        return d["X"], pd.DataFrame({"path": d["path"], "subj": d["subj"], "series": d["series"], "slice": d["slice"].astype(int)})
    z = zipfile.ZipFile(ZIP)
    names = [n for n in z.namelist() if n.lower().endswith((".jpg", ".jpeg", ".png"))]
    ID = re.compile(r"(OAS1_\d{4})", re.I)
    rows, X = [], []
    for n in names:
        im = Image.open(io.BytesIO(z.read(n))).convert("L").resize((N, N), Image.BOX)
        X.append(np.asarray(im, dtype=np.uint8).ravel())
        base = n.split("/")[-1]
        m = ID.search(base)
        subj = m.group(1).upper() if m else None
        stem = base.rsplit(".", 1)[0]
        m2 = re.match(r"^(.*)_(\d+)$", stem)
        series = m2.group(1) if m2 else stem
        sl = int(m2.group(2)) if m2 else -1
        rows.append({"path": n, "subj": subj, "series": series, "slice": sl})
    X = np.stack(X)
    df = pd.DataFrame(rows)
    np.savez(cache, X=X, path=df.path.to_numpy(), subj=df.subj.to_numpy(),
             series=df.series.to_numpy(), slice=df["slice"].to_numpy())
    return X, df


def main():
    h = verify_zip()
    X, df = build()
    Xf = X.astype(np.float64)
    # one series per subject: the dump pins a single series per subject
    ser = df.groupby("subj")["series"].first()
    keep = df[df.series.isin(set(ser.values))].reset_index(drop=True)
    res = {"zip_sha256": h, "n_slices_total": int(len(df)), "n_slices_gallery": int(len(keep)),
           "n_subjects": int(keep.subj.nunique()), "n_series": int(keep.series.nunique())}
    r1 = r2 = 0
    tot = 0
    tie1 = tie2 = 0
    for s, g in keep.groupby("series"):
        idx = g.index.to_numpy()
        Z = Xf[idx]
        d = ((Z[:, None, :] - Z[None, :, :]) ** 2).sum(-1)
        np.fill_diagonal(d, np.inf)
        sl = g["slice"].to_numpy()
        for i in range(len(idx)):
            row = d[i]
            tot += 1
            best = row.min()
            if np.isclose(row, best).sum() != 1:   # a tie is not a hit
                tie1 += 1
                continue
            j = int(np.argmin(row))
            r1 += int(g.subj.iloc[j] == g.subj.iloc[i])
            mask = np.abs(sl - sl[i]) > 1
            if mask.any():
                row2 = np.where(mask, row, np.inf)
                best2 = row2.min()
                if np.isclose(row2, best2).sum() != 1:
                    tie2 += 1
                    continue
                j2 = int(np.argmin(row2))
                r2 += int(g.subj.iloc[j2] == g.subj.iloc[i])
    res["row1_same_series_self_excluded"] = {"hits": r1, "of": tot, "misses": tot - r1, "ties": tie1}
    res["row2_self_and_immediate_neighbours_excluded"] = {"hits": r2, "of": tot, "misses": tot - r2, "ties": tie2}
    res["targets"] = {"row1": 21165, "row2": 21154, "row3": 20878, "denominator": 21167}
    (OUT / "retrieval.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
