#!/usr/bin/env python3
"""Recompute the donor arm and the 140-swap column from the repository's own run.

The four rows this probe answers are N26 and N37 (the donor arm) and N38 and N39 (the
140-swap column). Their published values were carried as quoted because the run's outputs
were never kept. The code that produced them is in the tree: exp2.py fits the five arms on
the 205-subject panel and writes scores_per_subject.csv. This script runs that file
unmodified and computes the four rows from its per-subject scores, under the definitions
the rows and definitions.md state.

Nothing here changes a design. The panel, the arms, the seeds and the readouts are
exp2.py's; the only additions are the two derived statistics the tree never computed:
the donor arm's balanced accuracy, and the 140-swap movement restricted to the 65 targeted
subjects, which exp2.py averages over all 140.

    export OASIS_AUDIT_DATA_ROOT=~/oasis-audit-data
    python3 research/donor_140swap_20261213/run.py [--out DIR]

It writes outputs/results.json and nothing else. It does not edit claims/claim_table.csv;
the rows it bears on are listed in patches/claim_rows.json for a later merge.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
READOUTS = ["1nn", "5nn", "centroid", "logistic", "mlp"]
EXP2 = os.path.join(ROOT, "experiments", "03_wrong_label_adoption", "exp2.py")
FEAT = os.path.join(ROOT, "experiments", "03_wrong_label_adoption", "feat.py")
TREE_RESULTS = os.path.join(ROOT, "experiments", "14_table2_and_identity", "table2_oasis",
                            "wrong_label", "out", "results_final.json")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def list_hash(directory, suffix):
    """sha256 of the sorted 'hash  name' lines, the form the repository pins."""
    lines = []
    for name in sorted(os.listdir(directory)):
        if name.endswith(suffix):
            lines.append("%s  %s\n" % (sha256(os.path.join(directory, name)), name))
    lines.sort()
    return hashlib.sha256("".join(lines).encode()).hexdigest(), len(lines)


def prepare(data_root, config):
    """Check the inputs, build the feature arrays if they are not staged, return hashes."""
    want = config["inputs"]["hashes"]
    oas = os.path.join(data_root, "wrong_label")
    vol_dir, feat_dir = os.path.join(oas, "vol"), os.path.join(oas, "feat")
    sessions = os.path.join(oas, "sessions.parquet")
    if not os.path.exists(sessions):
        sys.exit("no %s; stage the mirror's metadata/sessions.parquet there first" % sessions)
    got = sha256(sessions)
    if got != want["sessions_parquet_sha256"]:
        sys.exit("sessions.parquet is %s, the run read %s" % (got, want["sessions_parquet_sha256"]))
    have = len([f for f in os.listdir(feat_dir) if f.endswith(".npy")]) if os.path.isdir(feat_dir) else 0
    if have != want["feature_arrays"]:
        if not os.path.isdir(vol_dir):
            sys.exit("no feature arrays and no volumes under %s" % oas)
        got, n = list_hash(vol_dir, ".nii.gz")
        if got != want["volumes_sha256_of_sorted_list"]:
            sys.exit("volumes are %s (%d files), the run read %s"
                     % (got, n, want["volumes_sha256_of_sorted_list"]))
        env = dict(os.environ, OASIS_AUDIT_DATA_ROOT=data_root)
        subprocess.run([sys.executable, FEAT, "1000000"], check=True, env=env)
    got, n = list_hash(feat_dir, ".npy")
    if got != want["features_sha256_of_sorted_list"]:
        sys.exit("feature arrays are %s (%d files), the run read %s"
                 % (got, n, want["features_sha256_of_sorted_list"]))
    return {"sessions_parquet_sha256": sha256(sessions),
            "features_sha256_of_sorted_list": got, "feature_arrays": n}


def run_exp2(data_root):
    env = dict(os.environ, OASIS_AUDIT_DATA_ROOT=data_root)
    subprocess.run([sys.executable, EXP2], check=True, env=env)
    out = os.path.join(data_root, "wrong_label", "out", "results_final.json")
    with open(out) as fh:
        mine = json.load(fh)
    with open(TREE_RESULTS) as fh:
        tree = json.load(fh)
    worst, compared = 0.0, 0
    for arm in tree:
        for r in tree[arm]:
            for field, ref in tree[arm][r].items():
                got = mine[arm][r][field]
                for a, b in zip(np.atleast_1d(got), np.atleast_1d(ref)):
                    worst = max(worst, abs(float(a) - float(b)))
                    compared += 1
    return mine, worst, compared, sha256(out)


def balanced_accuracy(score, label):
    pred = (score > 0.5).astype(int)
    return float(np.mean([(pred[label == c] == c).mean() for c in (0, 1)]))


def compute(data_root):
    out = os.path.join(data_root, "wrong_label", "out")
    d = pd.read_csv(os.path.join(out, "scores_per_subject.csv"))
    swaps = pd.read_csv(os.path.join(out, "label_swaps.csv"))
    targeted = set(swaps.loc[swaps.arm == "arm3m", "subject_id"])
    mask = d.subject_id.isin(targeted).to_numpy()
    label = d.label.to_numpy()
    sign = np.where(label == 0, 1.0, -1.0)

    def col(arm, readout):
        return d["%s__%s" % (arm, readout)].to_numpy()

    res = {"n": {"evaluation_subjects": int(len(d)), "targeted": int(mask.sum()),
                 "untouched_in_evaluation": int(len(d) - mask.sum()),
                 "targeted_impaired": int((label[mask] == 1).sum()),
                 "targeted_control": int((label[mask] == 0).sum())},
           "arms": {}, "rows": {}}

    for arm in ("correct", "donor", "swap65", "swap140", "unrelated"):
        key = {"swap65": "arm3m", "swap140": "swapped"}.get(arm, arm)
        res["arms"][arm] = {"mean_score": {r: float(col(key, r).mean()) for r in READOUTS}}

    res["arms"]["correct"]["accuracy_140"] = {
        r: float(((col("correct", r) > 0.5).astype(int) == label).mean()) for r in READOUTS}
    res["arms"]["donor"]["balanced_accuracy_140"] = {
        r: balanced_accuracy(col("donor", r), label) for r in READOUTS}

    control65 = {r: float((sign * (col("unrelated", r) - col("correct", r)))[mask].mean())
                 for r in READOUTS}
    control140 = {r: float((sign * (col("unrelated", r) - col("correct", r))).mean())
                  for r in READOUTS}
    res["arms"]["unrelated"]["control_65"] = control65
    res["arms"]["unrelated"]["control_140"] = control140

    # N26: correct-arm score minus donor-arm score, mean over all 140 (the row's own note)
    toward_donor = {r: float((col("correct", r) - col("donor", r)).mean()) for r in READOUTS}
    # N37: the same signed movement against the unrelated-swap control, on the 65 targeted
    donor_vs_control = {r: float((sign * (col("donor", r) - col("unrelated", r)))[mask].mean())
                        for r in READOUTS}
    res["arms"]["donor"]["movement_toward_donor_140"] = toward_donor
    res["arms"]["donor"]["movement_vs_unrelated_control_65"] = donor_vs_control

    for name, key in (("swap65", "arm3m"), ("swap140", "swapped")):
        person = {r: float((sign * (col(key, r) - col("correct", r)))[mask].mean())
                  for r in READOUTS}
        res["arms"][name]["person_specific_65"] = person
        res["arms"][name]["control_adjusted_65"] = {
            r: float(person[r] - control65[r]) for r in READOUTS}

    res["rows"]["N26"] = {
        "balanced_accuracy_140": res["arms"]["donor"]["balanced_accuracy_140"],
        "movement_toward_donor_140": toward_donor,
        "range": [min(toward_donor.values()), max(toward_donor.values())]}
    res["rows"]["N37"] = {
        "movement_vs_unrelated_control_65": donor_vs_control,
        "range": [min(donor_vs_control.values()), max(donor_vs_control.values())]}
    res["rows"]["N38"] = {
        "swap65_person_specific": res["arms"]["swap65"]["person_specific_65"],
        "swap140_person_specific": res["arms"]["swap140"]["person_specific_65"]}
    res["rows"]["N39"] = {
        "swap65_control_adjusted": res["arms"]["swap65"]["control_adjusted_65"],
        "swap140_control_adjusted": res["arms"]["swap140"]["control_adjusted_65"]}
    # Recorded because the tree's stored diff field is not this quantity: it subtracts a
    # control averaged over all 140 while the row's definition puts the control on the 65.
    res["naive_diff_control_over_140"] = {
        name: {r: float(res["arms"][name]["person_specific_65"][r] - control140[r])
               for r in READOUTS} for name in ("swap65", "swap140")}
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(HERE, "outputs"))
    a = ap.parse_args()
    with open(os.path.join(HERE, "config.json"), encoding="utf-8") as fh:
        config = json.load(fh)
    data_root = os.environ.get(config["inputs"]["data_root"], "")
    if not data_root or not os.path.isdir(data_root):
        sys.exit("%s is not set to a staged data root" % config["inputs"]["data_root"])

    hashes = prepare(data_root, config)
    _, worst, compared, results_sha = run_exp2(data_root)
    res = compute(data_root)
    res["probe"] = config["probe"]
    res["params"] = config["params"]
    res["inputs"] = hashes
    res["reproduction"] = {
        "results_final_json_sha256": results_sha,
        "max_abs_diff_against_tree_file": worst,
        "floats_compared": compared,
        "note": ("exp2.py re-run against the public mirror, compared with the copy of its "
                 "output that the tree already holds; every float in both acquisition "
                 "configurations is compared.")}
    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, "results.json")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
        fh.write("\n")
    print("wrote %s" % path)
    for cid in ("N26", "N37", "N38", "N39"):
        print(cid, json.dumps(res["rows"][cid]["range"] if "range" in res["rows"][cid]
                              else res["rows"][cid], sort_keys=True))


if __name__ == "__main__":
    main()
