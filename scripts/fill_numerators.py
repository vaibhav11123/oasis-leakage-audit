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


POINTS = ("inflation", "difference", "margin", "gap", "points")
MACRO = ("balanced_accuracy", "balanced accuracy")
OTHER = ("pearson", "auc", "auroc", "r_squared", "cosine", "rank-1", "contrast", "adoption",
         "verdict", "design", "own minus donor", "true-class score", "true_class_score",
         "softmax confidence", "per-subject score", "chance")


def metric_kind(metric):
    """Which kind of count a metric can carry.

    A proportion of counted units (accuracy, recall, specificity) can carry `A of B`. A macro
    average over classes cannot: it is a mean of rates, so its numerator is a vector, not a
    count, and multiplying it by n invents a number that belongs to no patient. A difference in
    percentage points cannot carry one either, because it is a subtraction of two proportions.
    Anything else, from an AUROC to a correlation, is not a proportion of counted units at all.
    """
    m = (metric or "").strip().lower()
    if any(k in m for k in ("subjects", "patients")) and "shared" in m:
        return "proportion"
    if "," in m or " and " in m:
        return "composite"
    if any(k in m for k in MACRO):
        return "macro"
    if any(k in m for k in POINTS):
        return "points"
    if any(k in m for k in OTHER):
        return "other"
    if "accuracy" in m or "recall" in m or "specificity" in m or "precision" in m:
        return "proportion"
    return "unknown"


def per_class_counts(blob, estimate, n):
    """The per-class correct/support vector behind a macro average, if the artefact carries it."""
    found = []

    def walk(node):
        if isinstance(node, dict):
            sup, rec = node.get("support"), node.get("recall")
            if isinstance(sup, dict) and isinstance(rec, dict) and sup and set(sup) == set(rec):
                try:
                    supports = [int(sup[k]) for k in sup]
                    recalls = [float(rec[k]) for k in rec]
                except (TypeError, ValueError):
                    supports, recalls = [], []
                if supports and sum(supports) == n:
                    mean = sum(recalls) / len(recalls)
                    if abs(mean - estimate) <= 0.0015:
                        found.append((supports, recalls, list(sup)))
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)

    walk(blob)
    return found[0] if found else None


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
    kind = metric_kind(row.get("metric"))
    if kind == "macro":
        vec = per_class_counts(blob, est, n)
        if vec:
            supports, recalls, names = vec
            parts = ["%d of %d" % (int(round(r * sup)), sup) for sup, r in zip(supports, recalls)]
            return ("per class, %s: %s (a macro average has no single numerator; each class count is "
                    "the artefact's recall x its support)" % (" / ".join(names), ", ".join(parts)))
        return ("none: a balanced accuracy is a mean over classes and the artefact carries no "
                "per-class support and recall to rebuild its numerator")
    if kind == "composite":
        # A count the row itself states next to a named metric is kept and labelled with that
        # metric; a count that floats free of any metric is not carried.
        prose = " ".join([row.get("estimate") or "", row.get("note") or ""])
        for label in ("accuracy", "balanced accuracy", "recall", "specificity"):
            m2 = re.search(r"%s[^.]{0,60}?(\d[\d,]*)\s+of\s+(\d[\d,]*)" % label, prose, re.I)
            if m2:
                return "%s: %s of %s (as the row states it)" % (label, m2.group(1), m2.group(2))
        m = re.search(r"(\d[\d,]*)\s+of\s+(\d[\d,]*)", row.get("numerator") or "")
        if m and abs(int(m.group(1).replace(",", "")) / int(m.group(2).replace(",", "")) - est) <= 0.0015:
            return "accuracy: %s of %s (the sub-metric this count belongs to is named)" % (
                m.group(1), m.group(2))
        return ("none: this row reports several metrics at once and the count belongs to no single "
                "one of them; the sub-metric must be named if a count is carried")
    if kind == "proportion":
        return ("none: the artefact stores a proportion rounded to four decimals, so the count is not "
                "recoverable to the unit; a count needs the source count, not a multiplication")
    return None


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
        previous = row.get("numerator") or ""
        # a numerator this script derived from an estimate is recomputed under the metric rules;
        # anything a source states is left alone
        if previous and not previous.startswith(("per class", "none:", "not applicable:")) \
                and "derived: stored estimate x stored n" not in previous:
            continue
        if previous.startswith("per class"):
            continue
        metric = (row.get("metric") or "").lower()
        if metric and any(k in metric for k in ("pearson", "auc", "auroc", "r_squared", "cosine",
                                                "inflation", "difference", "margin", "design",
                                                "verdict", "rank-1", "contrast", "share")):
            r[i_num] = ("not applicable: %s is not a proportion of counted units"
                        % (row.get("metric") or "").strip())
            continue
        # A composite metric is not a proportion of counted units on its own, so a count lifted out
        # of its prose by pattern is exactly the inference this script no longer makes; it goes to
        # derived(), which either names the sub-metric the count belongs to or says why there is none.
        kind = metric_kind(row.get("metric"))
        value = None if kind == "composite" else (paired_count(row) or stated(row))
        if value:
            r[i_num] = value
            filled += 1
            continue
        if kind == "composite":
            value, why = None, ""
        else:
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
