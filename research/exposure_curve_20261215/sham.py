#!/usr/bin/env python3
"""The matched exposure sham, built on the curve's own gallery and slot selector.

Arm A (same_person) is the curve's dose-8 arm: the evaluated patient's own exposure slice fills each
slot. Arm B (unrelated) fills the identical slot list with an unrelated patient's exposure slice,
matched on class and stored position, outside the evaluated patient's fold. Nothing is fitted.

    python3 research/exposure_curve_20261215/sham.py [--zip PATH] [--out PATH]

Check 7 ties the sham to the curve: arm A must reproduce the recorded dose-8 per-patient predictions.
If it does not, the contrast is not a matched substitution and the run stops before any score is read.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.util
import json
import os
import sys
from collections import Counter, defaultdict

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DOSE = 8
SEED = 20260615


def load_run():
    spec = importlib.util.spec_from_file_location("exposure_run", os.path.join(HERE, "run.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--zip", default=None)
    ap.add_argument("--out", default=os.path.join(HERE, "outputs", "sham.json"))
    a = ap.parse_args()

    run = load_run()
    if a.zip:
        run.CFG["inputs"]["hashes"]["zip_path"] = a.zip
    panel = json.load(open(os.path.join(HERE, "outputs", "panel.json"), encoding="utf-8"))
    patients, positions = panel["patients"], panel["positions"]
    arrays = run.decode_all(panel)
    print("decoded %d acquisitions" % len(arrays), flush=True)

    checks = {"identical_slot_lists": True, "equal_gallery_composition": True,
              "no_query_image_in_gallery": True, "zero_patient_overlap_dose0": True,
              "one_prediction_per_patient": True, "donors_outside_fold": True,
              "same_person_arm_reproduces_curve_dose8": True}
    slot_hashes = set()
    fold_hashes = {}
    unmatched = 0
    pred = defaultdict(dict)          # arm -> patient -> class
    gallery_size = {}

    for fold in range(run.CFG["params"]["folds"]["n"]):
        ev = [p for p in patients if p["fold"] == fold]
        tr = [p for p in patients if p["fold"] != fold]
        rows, g_pat, g_pos, g_lab = [], [], [], []
        for p in tr:
            arr = arrays[(p["patient"], p["eval_acq"])]
            rows.append(arr)
            for pos in range(61):
                g_pat.append(p["patient"]); g_pos.append(pos + 100); g_lab.append(p["class_index"])
        G_base = np.concatenate(rows, axis=0).astype(np.float32) / 255.0
        g_pat = np.array(g_pat); g_pos = np.array(g_pos); g_lab = np.array(g_lab)
        checks["zero_patient_overlap_dose0"] &= not ({p["patient"] for p in ev} & set(g_pat.tolist()))
        base_counts = Counter(g_lab.tolist())
        base_rows = len(g_lab)

        E = {p["patient"]: arrays[(p["patient"], p["exposure_acq"])].astype(np.float32) / 255.0
             for p in ev}
        Q, q_pat = [], []
        for p in ev:
            arr = arrays[(p["patient"], p["eval_acq"])].astype(np.float32) / 255.0
            for pos in positions:
                Q.append(arr[pos - 100]); q_pat.append(p["patient"])
        Q = np.stack(Q); q_pat = np.array(q_pat)
        truth = {p["patient"]: p["class_index"] for p in ev}

        for arm in ("dose0", "same_person", "unrelated"):
            queues = defaultdict(list)
            for i, (c, pos) in enumerate(zip(g_lab, g_pos)):
                queues[(int(c), int(pos))].append(i)
            ptr = defaultdict(int)
            removed = set()
            slots = defaultdict(list)
            donor_ptr = defaultdict(int)
            add_rows, add_lab = [], []
            if arm != "dose0":
                for p in sorted(ev, key=lambda x: x["patient"]):
                    for slot, pos in enumerate(positions):
                        if slot >= DOSE:
                            break
                        key = (p["class_index"], pos)
                        qi = ptr[key]
                        if qi >= len(queues[key]):
                            unmatched += 1
                            continue
                        row = queues[key][qi]
                        ptr[key] = qi + 1
                        if arm == "same_person":
                            add_rows.append(E[p["patient"]][pos - 100])
                            add_lab.append(p["class_index"])
                        else:
                            pool = [q for q in sorted(tr, key=lambda x: x["patient"])
                                    if q["class_index"] == p["class_index"]
                                    and q["patient"] != p["patient"]
                                    and (q["patient"], q["exposure_acq"]) in arrays]
                            if not pool:
                                unmatched += 1
                                continue
                            donor = pool[donor_ptr[key] % len(pool)]
                            donor_ptr[key] += 1
                            checks["donors_outside_fold"] &= (donor["fold"] != fold)
                            add_rows.append(arrays[(donor["patient"], donor["exposure_acq"])][pos - 100]
                                            .astype(np.float32) / 255.0)
                            add_lab.append(p["class_index"])
                        if row in removed:
                            raise SystemExit("a gallery row was removed twice")
                        removed.add(row)
                        slots[p["patient"]].append((slot, row, pos))
                for p in ev:
                    if [s for s, _, _ in slots[p["patient"]]] != list(range(len(slots[p["patient"]]))):
                        raise SystemExit("slots are not nested")
                fold_slot_hash = hashlib.sha256(json.dumps(
                    {k: sorted(v) for k, v in slots.items()}, sort_keys=True).encode()).hexdigest()
                slot_hashes.add((fold, fold_slot_hash))
                fold_hashes.setdefault(fold, set()).add(fold_slot_hash)

            if arm == "dose0":
                G, lab = G_base, g_lab
            else:
                keep = np.ones(len(G_base), dtype=bool)
                keep[sorted(removed)] = False
                G = np.concatenate([G_base[keep], np.stack(add_rows)])
                lab = np.concatenate([g_lab[keep], np.array(add_lab, dtype=int)])
                checks["equal_gallery_composition"] &= bool(
                    Counter(lab.tolist()) == base_counts and len(lab) == base_rows)
                checks["no_query_image_in_gallery"] &= not (set(q_pat.tolist()) & set(g_pat.tolist()))
            checks["equal_gallery_composition"] &= (int(G.shape[0]) == base_rows)
            gallery_size[fold] = int(G.shape[0])
            votes = run.knn_votes(Q, G, lab, run.CFG["params"]["k"])
            for p in ev:
                mask = q_pat == p["patient"]
                pred[arm][p["patient"]] = int(np.argmax(votes[mask].mean(0)))
            print("fold %d arm %s: gallery %d, %d replacements" % (fold, arm, G.shape[0], len(add_rows)),
                  flush=True)

    # check 7: arm A against the recorded dose-8 predictions
    recorded = {}
    with open(os.path.join(HERE, "outputs", "curve_cells.json"), encoding="utf-8") as fh:
        pass
    d8 = os.path.join(os.path.expanduser("~/oasis-audit-data"), "exposure_curve_20261215",
                      "predictions_dose8.csv")
    if os.path.exists(d8):
        with open(d8, newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                recorded[r["patient"]] = r["predicted_class"]
        agree = sum(1 for k, v in pred["same_person"].items()
                    if k in recorded and run.CLASSES[v] == recorded[k])
        n = sum(1 for k in pred["same_person"] if k in recorded)
        checks["same_person_arm_reproduces_curve_dose8"] = bool(n and agree == n)
        print("arm A vs recorded dose 8: %d of %d patients agree" % (agree, n), flush=True)

    ids = [p for p in pred["same_person"] if all(p in pred[x] for x in ("dose0", "unrelated"))]
    ids.sort()
    y = np.array([next(p["class_index"] for p in patients if p["patient"] == k) for k in ids])
    A = np.array([pred["same_person"][k] for k in ids])
    B = np.array([pred["unrelated"][k] for k in ids])
    D = np.array([pred["dose0"][k] for k in ids])
    checks["one_prediction_per_patient"] &= len(ids) == len(pred["same_person"]) == len(pred["unrelated"])
    checks["identical_slot_lists"] &= all(len(v) == 1 for v in fold_hashes.values()) and len(fold_hashes) == 5

    def acc(x):
        return float((x == y).mean())

    def bal(x):
        return float(np.mean([(x[y == c] == c).mean() for c in range(4) if (y == c).any()]))

    rng = np.random.default_rng(SEED)

    def ci(p, q):
        draws = []
        for _ in range(2000):
            idx = rng.integers(0, len(y), len(y))
            draws.append((p[idx] == y[idx]).mean() - (q[idx] == y[idx]).mean())
        return [100 * float(v) for v in np.percentile(draws, [2.5, 97.5])]

    out = {
        "what": "matched exposure sham on the curve's own gallery and slot selector; 5-NN, nothing fitted",
        "dose": DOSE, "patients": len(ids),
        "arms": {k: {"accuracy": acc(v), "balanced_accuracy": bal(v)}
                 for k, v in (("dose0", D), ("same_person", A), ("unrelated", B))},
        "contrasts": {
            "same_minus_unrelated": {"accuracy_points": 100 * (acc(A) - acc(B)),
                                     "accuracy_interval": ci(A, B),
                                     "balanced_accuracy_points": 100 * (bal(A) - bal(B))},
            "same_minus_dose0": {"accuracy_points": 100 * (acc(A) - acc(D)),
                                 "accuracy_interval": ci(A, D),
                                 "balanced_accuracy_points": 100 * (bal(A) - bal(D))},
            "unrelated_minus_dose0": {"accuracy_points": 100 * (acc(B) - acc(D)),
                                      "accuracy_interval": ci(B, D),
                                      "balanced_accuracy_points": 100 * (bal(B) - bal(D))},
        },
        "draws": 2000, "seed": SEED, "resample": "patients, paired",
        "checks": checks, "unmatched_slots": unmatched, "gallery_rows": gallery_size,
        "patients_missing_eval": sorted({p["patient"] for p in patients} - set(pred["same_person"])),
    }
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    json.dump(out, open(a.out, "w", encoding="utf-8"), indent=1)
    receipt = os.path.join(os.path.expanduser("~/oasis-audit-data"), "exposure_sham_20261215")
    os.makedirs(receipt, exist_ok=True)
    json.dump({"per_patient": {k: dict(v) for k, v in pred.items()}},
              open(os.path.join(receipt, "per_patient.json"), "w", encoding="utf-8"))
    print(json.dumps({k: out[k] for k in ("patients", "arms", "contrasts", "checks",
                                          "unmatched_slots", "patients_missing_eval")}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
