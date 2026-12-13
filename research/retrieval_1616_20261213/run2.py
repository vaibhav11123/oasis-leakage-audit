#!/usr/bin/env python3
"""His instrument exactly: numeric minimum (visit, mpr_series), BOX 16x16, uint8, float64 Euclidean.

Hit only if the best own-person distance is strictly below the best rival distance. Two fingerprints
are printed so the selection and the decode can be diffed rather than eyeballed: the ordered path
hash and the pixel-byte hash.
"""
import hashlib, io, json, os, re, zipfile
from pathlib import Path
import numpy as np
import pandas as pd
from PIL import Image

HERE = Path(os.path.dirname(os.path.abspath(__file__)))
OUT = HERE / "outputs"
ZIP = os.environ.get("OASIS_ZIP", os.path.expanduser("~/oasis/imagesoasis.zip"))
N = 16
NAME = re.compile(r"^(OAS1_\d{4})_(MR\d+)_(mpr-\d+)_(\d+)\.(jpg|jpeg|png)$", re.I)

def main():
    z = zipfile.ZipFile(ZIP)
    recs = []
    for n in z.namelist():
        base = n.split("/")[-1]
        m = NAME.match(base)
        if not m:
            continue
        recs.append({"path": n, "subj": m.group(1).upper(), "visit": int(m.group(2)[2:]),
                     "mpr": int(m.group(3).split("-")[1]), "slice": int(m.group(4))})
    df = pd.DataFrame(recs)
    df = df.sort_values(["subj", "visit", "mpr", "slice"]).reset_index(drop=True)
    first = df.groupby("subj").first().reset_index()[["subj", "visit", "mpr"]].rename(
        columns={"visit": "v_min", "mpr": "m_min"})
    base = df.merge(first, on="subj")
    gal = base[(base.visit == base.v_min) & (base.mpr == base.m_min)].sort_values(["subj", "slice"]).reset_index(drop=True)
    # fingerprints on the selection
    paths = "\n".join(gal.path.tolist()) + "\n"
    pix = np.empty((len(gal), 256), np.uint8)
    for i, p in enumerate(gal.path):
        im = Image.open(io.BytesIO(z.read(p))).convert("L").resize((N, N), Image.Resampling.BOX)
        pix[i] = np.asarray(im, np.uint8).ravel()
    fp = {"path_sha256": hashlib.sha256(paths.encode()).hexdigest(),
          "pixel_sha256": hashlib.sha256(pix.tobytes()).hexdigest(),
          "n_rows": int(len(gal))}
    X = pix.astype(np.float64)
    sq = (X * X).sum(1)
    subj = gal.subj.to_numpy(); sl = gal["slice"].to_numpy()
    n = len(X)
    def nn_hits(exclude_adjacent):
        hits = 0
        for i0 in range(0, n, 256):
            i1 = min(i0 + 256, n)
            D = sq[i0:i1, None] + sq[None, :] - 2 * (X[i0:i1] @ X.T)
            for r, i in enumerate(range(i0, i1)):
                row = D[r].copy()
                same = subj == subj[i]
                if exclude_adjacent:
                    own = same & (np.abs(sl - sl[i]) <= 1)
                else:
                    own = same
                own[i] = True
                row[own] = np.inf
                j = int(np.argmin(row))
                # own-person candidate = the nearest remaining same-subject row
                ownrows = np.where((same) & (np.arange(n) != i))[0]
                if exclude_adjacent:
                    ownrows = ownrows[np.abs(sl[ownrows] - sl[i]) > 1]
                if len(ownrows) == 0:
                    continue
                d_own = float((X[ownrows] - X[i]) @ (X[ownrows] - X[i]).T) if False else float(((X[ownrows] - X[i]) ** 2).sum(1).min())
                d_riv = float(row[j])
                hits += int(d_own < d_riv)
        return hits
    res = {"instrument": "16x16 BOX, uint8 pixels, float64 Euclidean, hit only if own strictly beats rival",
           "fingerprints": fp, "his_fingerprints": {
               "path_sha256": "de596a5f2fb0eabd9d42e731c8388c2b1aba793e66d6e1df90a5667ecc8df99b",
               "pixel_sha256": "28f3950d317d37be74094736c8c9574dca5a5db8d4d884c47385d80b7539e688"},
           "n_gallery": n}
    res["row1"] = {"hits": nn_hits(False), "of": n}
    res["row2"] = {"hits": nn_hits(True), "of": n}
    # row 3: query the subject's next MPRAGE series in the same visit, one candidate per person
    nxt = base[(base.visit == base.v_min) & (base.mpr == base.m_min + 1)]
    hits = 0; tot = 0
    gal_by_slice = {s: g.reset_index(drop=True) for s, g in gal.groupby("slice")}
    for s, gq in nxt.groupby("slice"):
        g = gal_by_slice.get(s)
        if g is None or not len(g):
            continue
        Xg = X[g.index.to_numpy()]
        for _, r in gq.iterrows():
            im = Image.open(io.BytesIO(z.read(r.path))).convert("L").resize((N, N), Image.Resampling.BOX)
            qv = np.asarray(im, np.uint8).ravel().astype(np.float64)
            d = ((Xg - qv) ** 2).sum(1)
            j = int(np.argmin(d))
            tot += 1
            hits += int(g.subj.iloc[j] == r.subj)
    res["row3"] = {"hits": hits, "of": tot, "label": "same-visit, different-series retrieval at matched stored index"}
    (OUT / "retrieval_run2.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))

if __name__ == "__main__":
    main()
