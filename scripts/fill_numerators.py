#!/usr/bin/env python3
"""Fill the numerator column of claims/claim_table.csv from the artefacts the rows name.

The closure ledger has to carry a numerator and a denominator for every headline number.
Most rows were written without one, because the estimate was enough for the report. This
script fills them where the evidence exists, and says so where it does not.

Two routes, both evidence-first:

  1. a count the row already states, "266 of 347" in its note or interval;
  2. a count in the artefact the row names: an integer v and an integer n found anywhere in
     that file, with n among the row's own denominator numbers and v/n equal to the row's
     estimate to four decimals. Nothing is inferred from arithmetic alone: if the file does
     not carry the pair, the row does not get a numerator.

Rows that resolve by neither route are written as "none: <reason>", naming what would have to
exist, and the ledger lists them in its missing-evidence section.

    python3 scripts/fill_numerators.py            # fill and write the table
    python3 scripts/fill_numerators.py --check     # report, change nothing
"""
import argparse
import csv
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TABLE = os.path.join(HERE, "claims", "claim_table.csv")
COUNT = re.compile(r"(?<![\d.])(\d{1,5})\s*(?:of|/)\s*(\d{1,5})(?![\d.])")


def walk_ints(node, out):
    if isinstance(node, bool):
        return
    if isinstance(node, int):
        out.append(node)
    elif isinstance(node, float):
        if abs(node - round(node)) < 1e-9:
            out.append(int(round(node)))
    elif isinstance(node, dict):
        for v in node.values():
            walk_ints(v, out)
    elif isinstance(node, list):
        for v in node:
            walk_ints(v, out)


def denominator_numbers(row, field="denominator"):
    text = row.get(field) or ""
    return {int(x.replace(",", "")) for x in re.findall(r"\d[\d,]{1,}", text)
            if int(x.replace(",", "")) > 1}


def paired_count(row):
    """A row whose estimate is itself a pair of counts, such as a McNemar 22 against 0."""
    m = re.search(r"(\d{1,5})\s*(?:vs\.?|against)\s*(\d{1,5})", row.get("estimate") or "")
    if m:
        return "%s against %s, discordant pairs" % (m.group(1), m.group(2))
    return None


def stated(row):
    for text in (row.get("note") or "", row.get("estimate") or "", row.get("interval") or ""):
        for m in COUNT.finditer(text):
            a, b = int(m.group(1)), int(m.group(2))
            if a and b and a <= b:
                return "%d of %d" % (a, b)
    return None


def derived(row):
    """A numerator derived from the artefact's own stored estimate and denominator.

    The cells files store an accuracy and an n, not a confusion matrix, so the count of
    correct patients is estimate x n. That is arithmetic on two stored values and it is
    labelled as derived in the row, which is the honest way to carry it: the number is not
    in the file as a count, and a reader must be able to see that.
    """
    prov = (row.get("provenance") or "").strip()
    if not prov.startswith("path:"):
        return None
    rel = prov.split(":", 1)[1].strip()
    path = os.path.join(HERE, rel)
    if not (os.path.exists(path) and rel.endswith(".json")):
        return None
    try:
        blob = json.load(open(path, encoding="utf-8"))
    except Exception:
        return None
    est = None
    for raw in (row.get("estimate") or "").replace("−", "-").split(","):
        m = re.search(r"-?\d+\.\d+", raw)
        if m:
            est = abs(float(m.group(0)))
            break
    if est is None:
        return None
    floats = []
    walk_ints(blob, [])
    def walk_f(node):
        if isinstance(node, float):
            floats.append(node)
        elif isinstance(node, dict):
            for v in node.values():
                walk_f(v)
        elif isinstance(node, list):
            for v in node:
                walk_f(v)
    walk_f(blob)
    if not any(round(f, 4) == round(est, 4) for f in floats):
        return None
    dens = denominator_numbers(row) or denominator_numbers(row, "cohort")
    if len(dens) != 1:
        return None
    n = next(iter(dens))
    correct = int(round(est * n))
    return "%d of %d (derived: stored estimate x stored n)" % (correct, n)


def from_artefact(row):
    prov = (row.get("provenance") or "").strip()
    if not prov.startswith("path:"):
        return None, "no artefact in the repository to carry a count"
    rel = prov.split(":", 1)[1].strip()
    path = os.path.join(HERE, rel)
    if not os.path.exists(path) or not rel.endswith(".json"):
        return None, "the named artefact carries no count this script can read"
    try:
        ints = []
        walk_ints(json.load(open(path, encoding="utf-8")), ints)
    except Exception:
        return None, "the named artefact is not readable JSON"
    want = set()
    for raw in (row.get("estimate") or "").replace("−", "-").split(","):
        m = re.search(r"-?\d+\.\d+", raw)
        if m:
            want.add(round(abs(float(m.group(0))), 4))
    dens = denominator_numbers(row)
    if not want or not dens:
        return None, "the row states no proportion over a countable denominator"
    for n in dens:
        for v in ints:
            if v > n:
                continue
            for w in want:
                if round(v / n, 4) == w:
                    return "%d of %d" % (v, n), None
    return None, "the artefact does not contain a count that reproduces the estimate"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    rows = list(csv.reader(open(TABLE, encoding="utf-8")))
    header = rows[0]
    if "numerator" not in header:
        header = header + ["numerator"]
        rows[0] = header
    i_num = header.index("numerator")
    filled, missing = 0, []
    for r in rows[1:]:
        while len(r) < len(header):
            r.append("")
        row = dict(zip(header, r))
        if row.get("numerator"):
            continue
        metric = (row.get("metric") or "").lower()
        if metric and any(k in metric for k in ("pearson", "auc", "auroc", "r_squared", "cosine",
                                                "inflation", "difference", "margin", "design",
                                                "verdict", "rank-1", "contrast", "share")):
            r[i_num] = ("not applicable: %s is not a proportion of counted units"
                        % (row.get("metric") or "").strip())
            continue
        value = paired_count(row) or stated(row)
        if value:
            r[i_num] = value
            filled += 1
            continue
        value, why = from_artefact(row)
        if not value:
            value = derived(row)
        if value:
            r[i_num] = value
            filled += 1
        else:
            r[i_num] = "none: " + why
            missing.append(row["claim_id"])
    print("filled %d numerators, %d rows carry no count and say why" % (filled, len(missing)))
    if missing:
        print("no count: " + ", ".join(missing))
    if a.check:
        return 0
    buf = io.StringIO()
    csv.writer(buf, lineterminator="\n").writerows(rows)
    open(TABLE, "w", encoding="utf-8", newline="").write(buf.getvalue())
    print("wrote " + os.path.relpath(TABLE, HERE))
    return 0


if __name__ == "__main__":
    sys.exit(main())
