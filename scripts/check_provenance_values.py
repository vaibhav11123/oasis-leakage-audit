#!/usr/bin/env python3
"""A path row must name a file that carries a number the row asserts, as a number.

`check_provenance.py` proves a named path exists. This proves it holds something: the first number
the row's estimate asserts, which is the quantity the row is about, has to appear in the file the
row names, at the precision the row writes it, and it has to be a value in the file rather than
digits inside some longer string: a sha256 happens to contain every short number eventually, so a
substring test lets a row be backed by a coincidence. A path that resolves to a command record, a
script or a prose page fails, which is the difference between a row that is backed and one that
merely points somewhere real.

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
# A number inside a string has to be a number there: bounded by something that is not a letter or
# digit, so the digits of a sha256 or a commit id cannot be read as values.
BOUNDED = re.compile(r"(?<![0-9A-Za-z_.])-?\d+(?:\.\d+)?(?![0-9A-Za-z_])")
THOUSANDS = re.compile(r"(?<=\d),(?=\d{3}\b)")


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


def values_in(path):
    """Every value in a file, split into numbers and strings.

    A row is backed by a number the file holds, not by digits that happen to sit inside a longer
    string. That distinction is the whole check: before this parsed values, a row passed when its
    number appeared inside a sha256, so a row could be backed by a coincidence. Strings are kept
    separate and are compared only when they parse as a number themselves.
    """
    numbers, strings = [], []
    if path.endswith(".json"):
        acc = []
        try:
            with open(path, encoding="utf-8") as fh:
                flatten(json.load(fh), acc)
        except Exception:  # noqa: BLE001 - a JSON that does not parse is read as text below
            acc = None
        if acc is not None:
            for item in acc:
                try:
                    numbers.append(float(item))
                except ValueError:
                    strings.append(item)
            return numbers, strings
    if path.endswith((".csv", ".tsv")):
        delim = "\t" if path.endswith(".tsv") else ","
        with open(path, encoding="utf-8", errors="replace", newline="") as fh:
            for row in csv.reader(fh, delimiter=delim):
                for cell in row:
                    try:
                        numbers.append(float(cell))
                    except ValueError:
                        strings.append(cell)
        return numbers, strings
    with open(path, encoding="utf-8", errors="replace") as fh:
        text = fh.read()
    for match in NUM.finditer(text):
        try:
            numbers.append(float(match.group(0)))
        except ValueError:
            pass
    return numbers, strings


def carries(values, token):
    """True when the file holds the number, at the precision the row writes it, as a number.

    A row may state a magnitude where the file stores a signed value, so the comparison is on
    absolute value as well as sign. What it may not do is match digits inside a string.
    """
    try:
        want = float(token)
    except ValueError:
        return False
    places = len(token.split(".")[1]) if "." in token else 0
    numbers, strings = values

    def ok(value):
        # The row's own sign is part of what it asserts. A row that states a magnitude may be
        # backed by a signed value of the same size, because the magnitude is the claim; a row
        # that states a signed value may not be backed by its opposite.
        if round(value, places) == want:
            return True
        return want > 0 and round(value, places) == -want

    for value in numbers:
        if ok(value):
            return True
    for item in strings:
        try:
            candidates = [float(item)]
        except ValueError:
            candidates = []
            for match in BOUNDED.finditer(THOUSANDS.sub("", item)):
                try:
                    candidates.append(float(match.group(0)))
                except ValueError:
                    pass
        for value in candidates:
            if ok(value):
                return True
    return False


def numbers_in(estimate):
    out = []
    for token in NUM.findall(THOUSANDS.sub("", estimate)):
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
        values = values_in(full)
        # A record in runs/provenance/ holds a command, a seed and hashes. It is not an artefact
        # that carries a result, so naming one is a declared limit by construction, never a pass.
        if path.startswith("runs/provenance/"):
            hit = False
        else:
            hit = carries(values, tokens[0])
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
    budget_path = os.path.join(ROOT, "claims", "declared_limits.budget")
    budget = None
    if os.path.exists(budget_path):
        for line in open(budget_path, encoding="utf-8"):
            line = line.strip()
            if line and not line.startswith("#"):
                budget = int(line)
                break
    if budget is not None and exempt > budget:
        problems.append(
            "claims/declared_limits.csv holds %d rows against a budget of %d: a new claim row quotes a "
            "number no shipped file carries. Either ship a file that carries it, or raise "
            "claims/declared_limits.budget in this commit and say why, because a declaration is a debt "
            "and not a pass" % (exempt, budget))
    print("provenance values: %d backed, %d declared with a reason, %d problem(s)"
          % (backed, exempt, len(problems)))
    if budget is not None:
        print("declared debt: %d row(s) against a budget of %d%s"
              % (exempt, budget, "" if exempt <= budget else " - over budget"))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
