#!/usr/bin/env python3
"""Fixed-budget exposure curve on the hash-verified Kaggle OASIS export.

Stages:
  inventory  count patients, sessions and acquisitions from the archive's member names
  panel      fix the evaluation and exposure acquisition per patient, the folds and the positions
  score      decode, build the per-fold gallery, run every dose, score the patients
  curve      pool the folds, bootstrap the changes from dose zero, write the CSV and the figure

Design and eligibility are frozen in spec.md, written before any score existed.
"""
from __future__ import annotations

import argparse
import csv as csvmod
import hashlib
import json
import os
import re
import zipfile
from collections import Counter, defaultdict

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, "config.json"), encoding="utf-8"))
OUT = os.path.join(HERE, "outputs")

CLASSES = ["Non Demented", "Very mild Dementia", "Mild Dementia", "Moderate Dementia"]
SHORT = ["non_demented", "very_mild", "mild", "moderate"]
PAT = re.compile(r"^(?:.*/)?Data/([^/]+)/OAS1_(\d{4})_MR(\d+)_mpr-(\d+)_(\d+)\.jpg$")


def resolve_zip(cli_path=None):
    """Where the verified export is, and whether it is the verified export.

    The path used to be a machine-local constant in config.json. It is now the `--zip` option, or
    `OASIS_AUDIT_EXPORT`, or the recorded path in that order, and the sha256 is checked before any
    image is decoded: an export that merely has the right file and subject counts is not the export.
    """
    import os as _os
    path = cli_path or _os.environ.get("OASIS_AUDIT_EXPORT") or CFG["inputs"]["hashes"]["zip_path"]
    if not path or not _os.path.exists(path):
        raise SystemExit("exposure: the export is not at %r; pass --zip or set OASIS_AUDIT_EXPORT"
                         % path)
    got = zip_sha256(path)
    want = CFG["inputs"]["hashes"]["zip_sha256"]
    if got != want:
        raise SystemExit("exposure: %s hashes to %s, not the verified export %s" % (path, got, want))
    return path


def zip_sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def members():
    out = []
    with zipfile.ZipFile(CFG["inputs"]["hashes"]["zip_path"]) as z:
        for name in z.namelist():
            m = PAT.match(name)
            if not m:
                continue
            cls, sub, mr, acq, pos = m.groups()
            out.append((name, cls, sub, int(mr), int(acq), int(pos)))
    return out


def stage_inventory():
    rows = members()
    per_acq = defaultdict(list)
    cls_of = {}
    for name, cls, sub, mr, acq, pos in rows:
        per_acq[(sub, mr, acq)].append(pos)
        cls_of[sub] = cls
    sizes = Counter(len(v) for v in per_acq.values())
    sess = defaultdict(list)
    for (sub, mr, acq), positions in per_acq.items():
        sess[(sub, mr)].append((acq, len(positions)))
    eligible = {}
    for (sub, mr), lst in sess.items():
        complete = sorted(a for a, n in lst if n == 61)
        if len(complete) >= 2:
            eligible.setdefault(sub, []).append((mr, complete))
    inv = {
        "zip_sha256": zip_sha256(CFG["inputs"]["hashes"]["zip_path"]),
        "members": len(rows),
        "acquisitions": len(per_acq),
        "slice_counts": {str(k): v for k, v in sorted(sizes.items())},
        "patients": len(cls_of),
        "sessions": len(sess),
        "class_supports": {c: sum(1 for s, k in cls_of.items() if k == c) for c in CLASSES},
        "eligible_patients": len(eligible),
        "eligible_class_supports": {c: sum(1 for s in eligible if cls_of[s] == c) for c in CLASSES},
        "sessions_per_patient": dict(Counter(len(v) for v in eligible.values())),
        "complete_acquisitions_per_session": dict(
            Counter(len(a) for v in eligible.values() for _, a in v)),
        "positions": [min(min(v) for v in per_acq.values()), max(max(v) for v in per_acq.values())],
    }
    assert inv["zip_sha256"] == CFG["inputs"]["hashes"]["zip_sha256"], "the archive is not the hash-verified export"
    os.makedirs(OUT, exist_ok=True)
    json.dump(inv, open(os.path.join(OUT, "inventory.json"), "w", encoding="utf-8"), indent=1)
    print(json.dumps(inv, indent=1))
    return inv


def stage_panel():
    rows = members()
    per_acq = defaultdict(list)
    cls_of = {}
    for name, cls, sub, mr, acq, pos in rows:
        per_acq[(sub, mr, acq)].append(pos)
        cls_of[sub] = cls
    per_patient = defaultdict(dict)
    for (sub, mr, acq), positions in per_acq.items():
        if len(positions) == 61:
            per_patient[sub].setdefault(mr, []).append(acq)
    panel = []
    for sub in sorted(cls_of):
        options = sorted((int(mr), sorted(a)) for mr, a in per_patient[sub].items() if len(a) >= 2)
        assert options, "patient %s has no session with two complete acquisitions" % sub
        mr, acqs = options[0]
        panel.append({"patient": sub, "class": cls_of[sub],
                      "class_index": CLASSES.index(cls_of[sub]),
                      "session": mr, "eval_acq": acqs[0], "exposure_acq": acqs[1]})
    rng = np.random.default_rng(CFG["params"]["folds"]["seed"])
    by_class = defaultdict(list)
    for p in panel:
        by_class[p["class_index"]].append(p["patient"])
    fold_of = {}
    for ci in sorted(by_class):
        subs = list(by_class[ci])
        rng.shuffle(subs)
        for i, s in enumerate(subs):
            fold_of[s] = i % CFG["params"]["folds"]["n"]
    for p in panel:
        p["fold"] = fold_of[p["patient"]]
    counts = Counter(p["fold"] for p in panel)
    out = {
        "patients": panel,
        "positions": CFG["params"]["evaluation_positions"],
        "n_patients": len(panel),
        "fold_sizes": {str(k): v for k, v in sorted(counts.items())},
        "fold_class_supports": {
            str(f): {c: sum(1 for p in panel if p["fold"] == f and p["class_index"] == i)
                     for i, c in enumerate(CLASSES)} for f in sorted(counts)},
        "evaluation_slices": len(panel) * len(CFG["params"]["evaluation_positions"]),
    }
    json.dump(out, open(os.path.join(OUT, "panel.json"), "w", encoding="utf-8"), indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "patients"}, indent=1))
    return out


def decode_all(panel):
    want = set()
    for p in panel["patients"]:
        want.add((p["patient"], p["eval_acq"]))
        want.add((p["patient"], p["exposure_acq"]))
    size = CFG["params"]["feature"]["size"]
    out = {}
    with zipfile.ZipFile(CFG["inputs"]["hashes"]["zip_path"]) as z:
        for name in z.namelist():
            m = PAT.match(name)
            if not m:
                continue
            cls, sub, mr, acq, pos = m.groups()
            key = (sub, int(acq))
            if key not in want:
                continue
            img = Image.open(z.open(name)).convert("L").resize((size, size), Image.BOX)
            arr = np.asarray(img, dtype=np.uint8).reshape(-1)
            slot = out.setdefault(key, np.zeros((61, arr.size), dtype=np.uint8))
            slot[int(pos) - 100] = arr
    assert len(out) == len(want), "decoded %d of %d acquisitions" % (len(out), len(want))
    return out


def knn_votes(Q, G, labels, k):
    q2 = (Q * Q).sum(1)[:, None]
    g2 = (G * G).sum(1)[None, :]
    d = q2 + g2 - 2.0 * (Q @ G.T)
    idx = np.argpartition(d, k - 1, axis=1)[:, :k]
    rows = np.arange(d.shape[0])[:, None]
    order = np.lexsort((idx, d[rows, idx]), axis=1)
    idx = idx[rows, order]
    votes = np.zeros((d.shape[0], len(CLASSES)), dtype=np.float64)
    for j in range(k):
        np.add.at(votes, (np.arange(d.shape[0]), labels[idx[:, j]]), 1.0 / k)
    return votes


def stage_score():
    panel = json.load(open(os.path.join(OUT, "panel.json"), encoding="utf-8"))
    patients = panel["patients"]
    positions = panel["positions"]
    arrays = decode_all(panel)
    doses = CFG["params"]["doses"]
    cells = []
    per_dose_pred = defaultdict(dict)
    asserts = {"zero_patient_overlap_dose0": True, "no_eval_image_in_gallery": True,
               "identical_evaluation_rows": True, "equal_gallery_size": True,
               "equal_class_counts": True, "position_and_class_match": True,
               "nested_doses": True, "no_double_removal": True, "unmatched_replacements": 0}
    gallery_sizes = defaultdict(set)
    eval_row_hashes = set()

    for fold in range(CFG["params"]["folds"]["n"]):
        ev = [p for p in patients if p["fold"] == fold]
        tr = [p for p in patients if p["fold"] != fold]
        g_pat, g_pos, g_lab, rows = [], [], [], []
        for p in tr:
            arr = arrays[(p["patient"], p["eval_acq"])]
            rows.append(arr)
            for pos in range(61):
                g_pat.append(p["patient"]); g_pos.append(pos + 100); g_lab.append(p["class_index"])
        G_base = np.concatenate(rows, axis=0).astype(np.float32) / 255.0
        g_pat = np.array(g_pat); g_pos = np.array(g_pos); g_lab = np.array(g_lab)
        assert G_base.shape[0] == len(g_pat)
        # dose-0 patient overlap: the base gallery holds only patients outside the fold
        ev_ids = {p["patient"] for p in ev}
        assert not (ev_ids & set(g_pat.tolist())), "an evaluated patient is in the base gallery"
        # every gallery row's identity, so an evaluation image can be looked for at every dose
        gallery_ids = {(pa, p["eval_acq"], po) for pa, po in zip(g_pat.tolist(), g_pos.tolist())
                       for p in [next(q for q in tr if q["patient"] == pa)]}

        queues = defaultdict(list)
        for i, (c, pos) in enumerate(zip(g_lab, g_pos)):
            queues[(int(c), int(pos))].append(i)
        ptr = defaultdict(int)
        removed = set()
        exposure = defaultdict(list)
        for p in sorted(ev, key=lambda x: x["patient"]):
            for slot, pos in enumerate(positions):
                key = (p["class_index"], pos)
                qi = ptr[key]
                if qi >= len(queues[key]):
                    asserts["unmatched_replacements"] += 1
                    continue
                row = queues[key][qi]
                ptr[key] = qi + 1
                assert row not in removed, "a gallery row was removed twice"
                assert (int(g_lab[row]), int(g_pos[row])) == key, "donor does not match class and position"
                removed.add(row)
                exposure[p["patient"]].append((slot, row, pos))
        for p in ev:
            slots = [s for s, _, _ in exposure[p["patient"]]]
            assert slots == list(range(len(slots))), "exposure slots are not nested"

        E = {p["patient"]: arrays[(p["patient"], p["exposure_acq"])].astype(np.float32) / 255.0
             for p in ev}
        Q, q_pat = [], []
        for p in ev:
            arr = arrays[(p["patient"], p["eval_acq"])].astype(np.float32) / 255.0
            for pos in positions:
                Q.append(arr[pos - 100]); q_pat.append(p["patient"])
        Q = np.stack(Q); q_pat = np.array(q_pat)
        eval_ids = {(x, next(p["eval_acq"] for p in ev if p["patient"] == x), pos)
                    for x in q_pat.tolist() for pos in positions}
        assert not (eval_ids & gallery_ids), "an evaluation image sits in the base gallery"
        eval_row_hashes.add(hashlib.sha256(Q.tobytes()).hexdigest())
        truth = {p["patient"]: p["class_index"] for p in ev}

        for dose in doses:
            drop = set()
            add_rows, add_lab = [], []
            for p in ev:
                for slot, row, pos in exposure[p["patient"]][:dose]:
                    drop.add(row)
                    add_rows.append(E[p["patient"]][pos - 100])
                    add_lab.append(p["class_index"])
            keep = np.ones(len(G_base), dtype=bool)
            keep[sorted(drop)] = False
            G = np.concatenate([G_base[keep], np.stack(add_rows) if add_rows else np.zeros((0, 256))])
            lab = np.concatenate([g_lab[keep], np.array(add_lab, dtype=int)]) if add_rows else g_lab[keep]
            assert G.shape[0] == G_base.shape[0], "gallery size moved with the dose"
            assert Counter(lab.tolist()) == Counter(g_lab.tolist()), "class counts moved with the dose"
            gallery_sizes[fold].add(int(G.shape[0]))
            if add_rows:
                for p in ev:
                    for slot, row, pos in exposure[p["patient"]][:dose]:
                        assert (p["class_index"], pos) == (int(g_lab[row]), int(g_pos[row]))
                assert not (eval_ids & {(p["patient"], p["exposure_acq"], pos)
                                        for p in ev for pos in positions}), "exposure row is an eval image"
            votes = knn_votes(Q, G, lab, CFG["params"]["k"])
            y_true = np.array([truth[x] for x in q_pat])
            pred_pat = {}
            for p in ev:
                mask = q_pat == p["patient"]
                pred_pat[p["patient"]] = int(np.argmax(votes[mask].mean(0)))
            y_true_pat = np.array([truth[p["patient"]] for p in ev])
            y_pred_pat = np.array([pred_pat[p["patient"]] for p in ev])
            per_dose_pred[dose][fold] = (y_true_pat, y_pred_pat)
            rec = [float(((y_true_pat == c) & (y_pred_pat == c)).sum() / max((y_true_pat == c).sum(), 1))
                   for c in range(len(CLASSES))]
            cells.append({"fold": fold, "dose": dose,
                          "accuracy": float((y_true_pat == y_pred_pat).mean()),
                          "balanced_accuracy": float(np.mean(rec)), "recall": rec,
                          "n_patients": int(len(y_true_pat)), "gallery_rows": int(G.shape[0])})

    assert all(len(v) == 1 for v in gallery_sizes.values()), "gallery size varies within a fold"
    asserts["identical_evaluation_rows"] = len(eval_row_hashes) == CFG["params"]["folds"]["n"]
    assert asserts["identical_evaluation_rows"], "the evaluation rows are not identical across doses"
    json.dump({"cells": cells, "asserts": asserts, "eval_row_hashes": sorted(eval_row_hashes),
               "gallery_sizes": {str(k): sorted(v)[0] for k, v in gallery_sizes.items()}},
              open(os.path.join(OUT, "curve_cells.json"), "w", encoding="utf-8"), indent=1)
    priv = os.path.expanduser(CFG["params"]["private_root"])
    os.makedirs(priv, exist_ok=True)
    for dose, by_fold in per_dose_pred.items():
        with open(os.path.join(priv, "predictions_dose%d.csv" % dose), "w", encoding="utf-8") as fh:
            fh.write("fold,patient,true_class,predicted_class\n")
            for fold, (yt, yp) in sorted(by_fold.items()):
                ev = [p for p in patients if p["fold"] == fold]
                for p, t, y in zip(ev, yt, yp):
                    fh.write("%d,%s,%s,%s\n" % (fold, p["patient"], CLASSES[int(t)], CLASSES[int(y)]))
    print(json.dumps({"asserts": asserts,
                      "gallery_sizes": {str(k): sorted(v)[0] for k, v in gallery_sizes.items()}}, indent=1))


def stage_curve():
    doses = CFG["params"]["doses"]
    priv = os.path.expanduser(CFG["params"]["private_root"])
    pooled = {}
    for dose in doses:
        yt, yp, fold = [], [], []
        with open(os.path.join(priv, "predictions_dose%d.csv" % dose), encoding="utf-8") as fh:
            for row in csvmod.DictReader(fh):
                yt.append(CLASSES.index(row["true_class"]))
                yp.append(CLASSES.index(row["predicted_class"]))
                fold.append(int(row["fold"]))
        pooled[dose] = (np.array(yt), np.array(yp), np.array(fold))
    n = len(pooled[0][0])
    assert all(len(pooled[d][0]) == n for d in doses)

    def metrics(yt, yp):
        rec = [float(((yt == c) & (yp == c)).sum() / max((yt == c).sum(), 1))
               for c in range(len(CLASSES))]
        return float((yt == yp).mean()), float(np.mean(rec)), rec

    rows = []
    for dose in doses:
        yt, yp, _ = pooled[dose]
        acc, bal, rec = metrics(yt, yp)
        rows.append({"dose": dose, "accuracy": acc, "balanced_accuracy": bal, "recall": rec,
                     "n_patients": n})
    rng = np.random.default_rng(CFG["params"]["bootstrap"]["seed"])
    draws = CFG["params"]["bootstrap"]["draws"]
    base_yt, base_yp, _ = pooled[0]
    idxs = rng.integers(0, n, size=(draws, n))
    for row in rows:
        yt, yp, _ = pooled[row["dose"]]
        dacc, dbal = np.empty(draws), np.empty(draws)
        for i, ix in enumerate(idxs):
            a0, b0, _ = metrics(base_yt[ix], base_yp[ix])
            a1, b1, _ = metrics(yt[ix], yp[ix])
            dacc[i] = a1 - a0
            dbal[i] = b1 - b0
        row["delta_accuracy"] = row["accuracy"] - rows[0]["accuracy"]
        row["delta_balanced_accuracy"] = row["balanced_accuracy"] - rows[0]["balanced_accuracy"]
        row["delta_accuracy_ci"] = [float(np.percentile(dacc, 2.5)), float(np.percentile(dacc, 97.5))]
        row["delta_balanced_ci"] = [float(np.percentile(dbal, 2.5)), float(np.percentile(dbal, 97.5))]
    cells = json.load(open(os.path.join(OUT, "curve_cells.json"), encoding="utf-8"))["cells"]
    out = {"doses": rows, "n_patients": n, "classes": SHORT, "bootstrap": CFG["params"]["bootstrap"],
           "conditional_on": "the five folds and the gallery construction", "fold_cells": cells}
    json.dump(out, open(os.path.join(OUT, "curve_pooled.json"), "w", encoding="utf-8"), indent=1)
    with open(os.path.join(OUT, "curve.csv"), "w", encoding="utf-8") as fh:
        fh.write("dose,accuracy,balanced_accuracy,recall_non_demented,recall_very_mild,recall_mild,"
                 "recall_moderate,delta_accuracy,delta_accuracy_lo,delta_accuracy_hi,"
                 "delta_balanced,delta_balanced_lo,delta_balanced_hi,"
                 "delta_accuracy_points,delta_accuracy_points_lo,delta_accuracy_points_hi,"
                 "delta_balanced_points,delta_balanced_points_lo,delta_balanced_points_hi,"
                 "n_patients\n")
        for r in rows:
            fh.write(",".join(str(x) for x in [
                r["dose"], round(r["accuracy"], 6), round(r["balanced_accuracy"], 6),
                *[round(x, 6) for x in r["recall"]],
                round(r["delta_accuracy"], 6), round(r["delta_accuracy_ci"][0], 6),
                round(r["delta_accuracy_ci"][1], 6), round(r["delta_balanced_accuracy"], 6),
                round(r["delta_balanced_ci"][0], 6), round(r["delta_balanced_ci"][1], 6),
                round(100 * r["delta_accuracy"], 4), round(100 * r["delta_accuracy_ci"][0], 4),
                round(100 * r["delta_accuracy_ci"][1], 4), round(100 * r["delta_balanced_accuracy"], 4),
                round(100 * r["delta_balanced_ci"][0], 4), round(100 * r["delta_balanced_ci"][1], 4),
                r["n_patients"]]) + "\n")
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        x = [r["dose"] for r in rows]
        fig, ax = plt.subplots(figsize=(6.0, 3.6), dpi=150)
        for key, label, colour, ci in (("accuracy", "accuracy", "#1f4e79", "delta_accuracy_ci"),
                                       ("balanced_accuracy", "balanced accuracy", "#a33b20", "delta_balanced_ci")):
            y = [r[key] for r in rows]
            ax.plot(x, y, marker="o", label=label, color=colour)
            lo = [r[key] + (r[ci][0] - r["delta_" + key]) for r in rows]
            hi = [r[key] + (r[ci][1] - r["delta_" + key]) for r in rows]
            ax.fill_between(x, lo, hi, color=colour, alpha=0.15, linewidth=0)
        ax.axhline(0.25, color="grey", linestyle=":", linewidth=1)
        ax.set_xlabel("exposure slices per evaluated patient in the gallery")
        ax.set_ylabel("patient-level score")
        ax.set_xticks(x)
        ax.set_ylim(0.15, 0.95)
        ax.legend(frameon=False, fontsize=8)
        ax.set_title("Fixed panel, fixed budget: score against same-patient exposure", fontsize=9)
        fig.tight_layout()
        fig.savefig(os.path.join(OUT, "curve.png"))
        print("figure written")
    except Exception as exc:  # noqa: BLE001
        print("figure not written:", exc)
    print(json.dumps(rows, indent=1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--zip", default=None, help="path to the verified export")
    ap.add_argument("stage", choices=["inventory", "panel", "score", "curve", "all"])
    a = ap.parse_args()
    if getattr(a, "zip", None) or os.environ.get("OASIS_AUDIT_EXPORT"):
        CFG["inputs"]["hashes"]["zip_path"] = resolve_zip(getattr(a, "zip", None))
    if a.stage in ("inventory", "all"):
        stage_inventory()
    if a.stage in ("panel", "all"):
        stage_panel()
    if a.stage in ("score", "all"):
        stage_score()
    if a.stage in ("curve", "all"):
        stage_curve()
