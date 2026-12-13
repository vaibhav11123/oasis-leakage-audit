#!/usr/bin/env python3
"""Re-run the crossover run's smoothing arms with the repository's own code.

Four steps, each one a script already in this tree, called with its own defaults:

1. `experiments/04_smoothing_tolerance/extract.py` writes the 24^3 volumes, 12 shards.
2. `analyze.py --blur 0,4,6,8` measures transfer and unseen-person AUROC per sigma.
3. `boot.py` recomputes the sigma-6 primary and sigma-4 secondary paired tests on 58 pairs.
4. `route_a.py` repeats the paired tests on the 81-pair widened panel.

Then it compares the six claim rows that cite the crossover run against these outputs, using
the per-row mapping declared in `config.json`, and writes `outputs/claim_rows.json`. A number
is compared at the precision the claim row writes it with.

    python3 research/smoothing_crossover_20261213/run.py [--out DIR]

Needs `OASIS_AUDIT_DATA_ROOT` with `kaggle/Data/` unpacked from the verified Kaggle archive.
Nothing here chooses a parameter: every sigma, seed, fold and readout is the script's own.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
EXP = os.path.join(ROOT, "experiments", "04_smoothing_tolerance")

NUMBER = re.compile(r"[-+]?\d*\.\d+|\d+")


def run(cmd, **kw):
    print("$ " + " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True, **kw)


def ensure_volumes(config, data_root):
    vol = os.path.join(data_root, "crossover", "vol")
    n = int(config["params"]["extract_shards"])
    have = [f for f in os.listdir(vol) if re.match(r"shard\d+\.npz$", f)] if os.path.isdir(vol) else []
    if len(have) >= n:
        print("volumes present: %d shards in %s" % (len(have), vol), flush=True)
        return vol
    os.makedirs(vol, exist_ok=True)
    for s in range(n):
        run([sys.executable, os.path.join(EXP, "extract.py"), str(s), str(n), vol])
    return vol


def load_jsonl(path):
    rows = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def build_arms(rows, config):
    reps = config["params"]["representations"]
    arms = {}
    for r in rows:
        if r["readout"] != config["params"]["readout"]:
            continue
        key = "%s.blur%g" % (r["rep"], r["blur"])
        # Drop the script's wall-clock field: it is not a measurement, and keeping it would
        # make the output drift between runs of identical arithmetic.
        arms[key] = {k: v for k, v in r.items() if k != "secs"}
    missing = [k for rep in reps for k in ("%s.blur0" % rep, "%s.blur4" % rep,
                                           "%s.blur6" % rep, "%s.blur8" % rep)
               if k not in arms]
    if missing:
        sys.exit("analyze.py did not produce %s" % ", ".join(missing))
    return arms


def lookup(arms, boot, route_a, path):
    """Resolve a dotted key declared in config.json against the three outputs."""
    neg = False
    if path.startswith("abs(") and path.endswith(")"):
        path, neg = path[4:-1], True
    if path.startswith("literal:"):
        return float(path.split(":", 1)[1])
    head, rest = path.split(".", 1)
    if head == "arms":
        rep, blur = rest.split(".", 1)
        field = blur.split(".", 1)[1]
        value = arms["%s.%s" % (rep, blur.split(".")[0])][field]
    elif head in ("boot", "route_a"):
        rep, sigma, field = rest.split(".", 1)[0], rest.split(".")[1], rest.split(".", 2)[2]
        node = (boot if head == "boot" else route_a)["%s_%g" % (rep, float(sigma))]
        for part in field.split("."):
            node = node[int(part)] if isinstance(node, list) else node[part]
        value = node
    else:
        raise KeyError(path)
    return abs(float(value)) if neg else float(value)


def claim_tokens(text):
    """Numeric tokens of a claim cell, with a sign taken from a preceding 'minus'."""
    out = []
    for m in NUMBER.finditer(text):
        tok = m.group(0)
        if tok.startswith(("+", "-")):
            out.append(tok)
            continue
        before = text[max(0, m.start() - 8):m.start()].lower()
        out.append(("-" if "minus" in before else "") + tok)
    return out


def matches(actual, token):
    """Compare at the precision the claim row writes the token with."""
    tok = token.lstrip("+")
    if "." not in tok:
        return int(round(actual)) == int(tok)
    dec = len(tok.split(".")[1])
    return abs(round(float(actual), dec) - float(tok)) < 1e-12


def build_claim_rows(arms, boot, route_a, config):
    table = {}
    with open(os.path.join(ROOT, "claims", "claim_table.csv"), newline="",
              encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            table[row["claim_id"]] = row
    out = {}
    for cid, spec in config["claim_map"].items():
        row = table[cid]
        result = {"claim": {"estimate": row["estimate"], "interval": row["interval"],
                            "outcome": row["outcome"]},
                  "clauses": [], "verdict": "reproduced"}
        for field in ("estimate", "interval"):
            tokens = claim_tokens(row[field])
            mapped = set()
            for key, index in spec.get(field) or []:
                if index >= len(tokens):
                    result["clauses"].append({"field": field, "key": key, "index": index,
                                              "claimed": None, "rerun": None,
                                              "match": False})
                    result["verdict"] = "not reproduced"
                    continue
                mapped.add(index)
                value = lookup(arms, boot, route_a, key)
                ok = matches(value, tokens[index])
                result["clauses"].append({"field": field, "key": key, "index": index,
                                          "claimed": tokens[index], "rerun": value,
                                          "match": ok})
                if not ok:
                    result["verdict"] = "not reproduced"
            skipped = [tokens[i] for i in range(len(tokens)) if i not in mapped]
            if skipped:
                result["clauses"].append({"field": field, "unmapped_tokens": skipped,
                                          "note": "counts or fixed bars, not measurements; "
                                                  "not scored"})
        out[cid] = result
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(HERE, "outputs"))
    a = ap.parse_args()

    with open(os.path.join(HERE, "config.json"), encoding="utf-8") as fh:
        config = json.load(fh)

    data_root = os.environ.get(config["inputs"]["data_root"], "")
    if not data_root or not os.path.isdir(data_root):
        sys.exit("%s is not set to a staged data root; this probe needs the inputs its "
                 "config.json names" % config["inputs"]["data_root"])
    images = os.path.join(data_root, "kaggle", "Data")
    if not os.path.isdir(images):
        sys.exit("no kaggle/Data under %s" % data_root)

    os.makedirs(a.out, exist_ok=True)
    vol = ensure_volumes(config, data_root)
    work = os.path.join(data_root, "crossover")
    os.makedirs(work, exist_ok=True)

    p = config["params"]
    results_jsonl = os.path.join(work, "smoothing_results.jsonl")
    if os.path.exists(results_jsonl):
        os.remove(results_jsonl)
    run([sys.executable, os.path.join(EXP, "analyze.py"),
         "--vol", vol, "--res", str(p["downsample_res"]),
         "--reps", ",".join(p["representations"]), "--readouts", p["readout"],
         "--blur", ",".join(str(int(s)) for s in p["sigmas_voxels_of_24cubed"]),
         "--out", results_jsonl])
    arms = build_arms(load_jsonl(results_jsonl), config)
    with open(os.path.join(a.out, "arms.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(arms, fh, indent=1, sort_keys=True)
        fh.write("\n")

    run([sys.executable, os.path.join(EXP, "boot.py")], cwd=EXP)
    with open(os.path.join(work, "boot.json"), encoding="utf-8") as fh:
        boot = json.load(fh)
    with open(os.path.join(a.out, "boot.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(boot, fh, indent=1, sort_keys=True)
        fh.write("\n")

    run([sys.executable, os.path.join(EXP, "route_a.py")], cwd=EXP)
    with open(os.path.join(work, "route_a.json"), encoding="utf-8") as fh:
        route_a = json.load(fh)
    with open(os.path.join(a.out, "route_a.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(route_a, fh, indent=1, sort_keys=True)
        fh.write("\n")

    claims = build_claim_rows(arms, boot, route_a, config)
    with open(os.path.join(a.out, "claim_rows.json"), "w", encoding="utf-8",
              newline="\n") as fh:
        json.dump(claims, fh, indent=1, sort_keys=True)
        fh.write("\n")

    for cid, r in sorted(claims.items()):
        print("%-4s %s" % (cid, r["verdict"]))
    print("wrote %s" % a.out)


if __name__ == "__main__":
    main()
