#!/usr/bin/env python3
"""A path row must name a file that carries a number the row asserts.

`check_provenance.py` proves a named path exists. This proves it holds something: the first number
the row's estimate asserts, which is the quantity the row is about, has to appear in the file the
row names, at the precision the row writes it. A path that resolves to a command record, a script or a prose page fails, which is the
difference between a row that is backed and one that merely points somewhere real.

A row that cannot pass yet is listed in `claims/declared_limits.csv` with the reason it cannot, and
that list is the only way past this check. A declared row that starts passing is an error too: an
exemption that is no longer needed hides the next defect behind a stale reason.

    python3 scripts/check_provenance_values.py       # exit 1 on any problem
"""
from __future__ import annotations

import csv
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TABLE = os.path.join(ROOT, "claims", "claim_table.csv")
DECLARED = os.path.join(ROOT, "claims", "declared_limits.csv")
NUM = re.compile(r"-?\d+\.\d+|-?\d+")


def flatten(obj, acc):
    if isinstance(obj, dict):
        for key, value in obj.items():
            acc.append(str(key))
            flatten(value, acc)
    elif isinstance(obj, list):
        for value in obj:
            flatten(value, acc)
    elif isinstance(obj, bool):
        return
    elif isinstance(obj, (int, float)):
        acc.append(repr(float(obj)))
    elif obj is not None:
        acc.append(str(obj))


def contents(path):
    """Every number and string in a file, as one string, for both exact and rounded comparison."""
    acc = []
    if path.endswith(".json"):
        try:
            with open(path, encoding="utf-8") as fh:
                flatten(json.load(fh), acc)
            return " ".join(acc)
        except Exception:  # noqa: BLE001 - a JSON that does not parse is compared as text
            pass
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def carries(text, token):
    """True when the file holds the number at the precision the row writes it."""
    if token in text:
        return True
    try:
        want = float(token)
    except ValueError:
        return False
    places = len(token.split(".")[1]) if "." in token else 0
    for match in NUM.finditer(text):
        try:
            if round(float(match.group(0)), places) == want:
                return True
        except ValueError:
            continue
    return False


def numbers_in(estimate):
    out = []
    for token in NUM.findall(estimate):
        digits = token.replace("-", "").replace(".", "")
        if len(digits) >= 2:
            out.append(token)
    return out


def declared_limits():
    if not os.path.exists(DECLARED):
        return {}
    with open(DECLARED, encoding="utf-8") as fh:
        return {row["claim_id"].strip(): row["reason"].strip() for row in csv.DictReader(fh)}


def main():
    declared = declared_limits()
    problems, backed, exempt, stale = [], 0, 0, []
    with open(TABLE, encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    ids = {r["claim_id"] for r in rows}
    for cid in declared:
        if cid not in ids:
            problems.append("declared_limits.csv names %s, which is not a row of the claim table" % cid)
    for row in rows:
        cid = row["claim_id"]
        prov = (row.get("provenance") or "").strip()
        if not prov.startswith("path:"):
            continue
        path = prov.split(":", 1)[1].split()[0]
        full = os.path.join(ROOT, path)
        if not os.path.exists(full):
            problems.append("%s: %s does not exist" % (cid, path))
            continue
        tokens = numbers_in(row.get("estimate") or "")
        if not tokens:
            continue
        # The headline is the first number the row asserts, which is what the row is about. A file
        # that carries the second and third but not the first is carrying a neighbouring quantity.
        text = contents(full)
        # A record in runs/provenance/ holds a command, a seed and hashes. It is not an artefact
        # that carries a result, so naming one is a declared limit by construction, never a pass.
        if path.startswith("runs/provenance/"):
            hit = False
        else:
            hit = carries(text, tokens[0])
        if cid in declared:
            if hit:
                stale.append(cid)
            else:
                exempt += 1
            continue
        if hit:
            backed += 1
        else:
            problems.append("%s: %s does not carry the row's headline number %s"
                            % (cid, path, tokens[0]))
    for cid in stale:
        problems.append("%s: declared in claims/declared_limits.csv but %s now carries its number; "
                        "remove the exemption" % (cid, "the file it names"))
    for p in problems:
        print("PROBLEM " + p)
    print("provenance values: %d backed, %d declared with a reason, %d problem(s)"
          % (backed, exempt, len(problems)))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
