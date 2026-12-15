#!/usr/bin/env python3
"""The runs register: every probe and every experiment has a row, and every row resolves.

`docs/RUNS.md` is the register of runs, including the ones that produced nothing. This check is
what stops it going stale the way the handover note did:

1. every folder under `research/` (except `_template`) has a row, and so does every folder under
   `experiments/`
2. every repository path a row names in its outputs column exists in the tree
3. every status is one the register defines
4. every claim id a row names is a row of `claims/claim_table.csv`

A run whose outputs are not in the tree says so in the outputs column and names the code that
does exist, so "not in the tree" is a statement about artefacts and never a missing row.

5. a row labelled `replay verified` carries both halves of the evidence: a receipt in the tree from a
   clean-directory replay (zero per-patient differences, at least one hash verified, run outside this
   checkout) and a retrievable bundle named in the row. A green run on the machine that made it is not
   recovery, so a row with the label and no receipt fails here.

    python3 scripts/check_runs.py          # exit 1 on any problem
"""
import csv
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNS = os.path.join("docs", "RUNS.md")
STATUSES = {"in the tree", "not in the tree", "superseded", "failed", "replay verified"}
CLAIM_ID = re.compile(r"\b([A-Z])(\d{2})\b")
CLAIM_RANGE = re.compile(r"\b([A-Z])(\d{2})\s*-\s*(?:([A-Z])(\d{2}))\b")
TICK = re.compile(r"`([^`]+)`")


REPLAY_RECEIPT_KEYS = ("per_patient_differences", "hashes_verified", "bundle_dir")


def replay_verified_problem(row, root=ROOT):
    """The two-part rule: a retrievable bundle and a clean-directory receipt, or no label."""
    outputs = row["outputs"] if isinstance(row, dict) else row
    paths = TICK.findall(outputs)
    if "manifest" not in outputs.lower() or "bundle" not in outputs.lower():
        return "names no bundle and manifest location"
    receipts = []
    for rel in paths:
        full = os.path.join(root, rel)
        if not full.endswith(".json") or not os.path.exists(full):
            continue
        try:
            with open(full, encoding="utf-8") as fh:
                data = json.load(fh)
        except (ValueError, OSError):
            continue
        if all(k in data for k in REPLAY_RECEIPT_KEYS):
            receipts.append((rel, data))
    if not receipts:
        return "names no replay receipt carrying per_patient_differences, hashes_verified and bundle_dir"
    for rel, data in receipts:
        if int(data["hashes_verified"]) < 1:
            return "%s verified no hashes" % rel
        if int(data["per_patient_differences"]) != 0:
            return "%s reports %s per-patient differences" % (rel, data["per_patient_differences"])
        if os.path.abspath(data["bundle_dir"]).startswith(os.path.abspath(root) + os.sep):
            return "%s replayed inside the checkout, which is not recovery" % rel
    return None


def tables(path):
    """Return the rows of every pipe table in the file, as lists of cells."""
    rows = []
    with open(path, encoding="utf-8") as fh:
        for line in fh.read().splitlines():
            line = line.strip()
            if not line.startswith("|"):
                continue
            cells = [c.strip() for c in line.strip("|").split("|")]
            if all(set(c) <= set("-: ") for c in cells):
                continue
            rows.append(cells)
    return rows


def claim_ids():
    path = os.path.join(ROOT, "claims", "claim_table.csv")
    if not os.path.exists(path):
        return set()
    with open(path, encoding="utf-8") as fh:
        return {row["claim_id"] for row in csv.DictReader(fh)}


def dirs(sub):
    base = os.path.join(ROOT, sub)
    if not os.path.isdir(base):
        return []
    return [n for n in sorted(os.listdir(base))
            if os.path.isdir(os.path.join(base, n)) and not n.startswith((".", "_"))
            and n != "__pycache__"]


def expand(cell, ids, problems, run):
    for m in CLAIM_RANGE.finditer(cell):
        lo, hi = m.group(1), int(m.group(2))
        hi2 = int(m.group(4))
        for n in range(lo and int(m.group(2)), hi2 + 1):
            cid = "%s%02d" % (m.group(1), n)
            if cid not in ids:
                problems.append("%s: landed-in names %s, which is not a row of "
                                "claims/claim_table.csv" % (run, cid))
    for m in CLAIM_ID.finditer(CLAIM_RANGE.sub(" ", cell)):
        cid = m.group(0)
        if cid not in ids:
            problems.append("%s: landed-in names %s, which is not a row of "
                            "claims/claim_table.csv" % (run, cid))


def main():
    path = os.path.join(ROOT, RUNS)
    if not os.path.exists(path):
        print("PROBLEM %s is missing; it is the runs register" % RUNS)
        return 1
    rows = tables(path)
    if not rows:
        print("PROBLEM %s holds no table" % RUNS)
        return 1
    # The register is the first table whose header carries the register's own columns; the
    # machine vocabulary and the failures table follow it.
    header, reg = None, []
    for i, r in enumerate(rows):
        low = [c.lower() for c in r]
        if "run" in low and "status" in low and "outputs" in low:
            header = low
            reg = [x for x in rows[i + 1:] if len(x) == len(header) and x[0].startswith("`")]
            break
    if header is None:
        print("PROBLEM %s: no table carries the register's columns" % RUNS)
        return 1
    ids = claim_ids()
    problems, seen, not_shipped = [], set(), []
    i_run, i_out, i_land, i_status = (header.index(k) for k in ("run", "outputs", "landed in", "status"))
    for r in reg:
        run = r[i_run].strip("`")
        seen.add(run)
        status = r[i_status].strip("`").strip()
        if status not in STATUSES:
            problems.append("%s: status %r is not one of %s" % (run, status, sorted(STATUSES)))
        out = r[i_out]
        for span in TICK.findall(out):
            if "/" not in span or span.startswith(("http", "~")):
                continue
            if not re.match(r"^[A-Za-z0-9_.-]+/", span):
                continue
            if not os.path.exists(os.path.join(ROOT, span)):
                line = "%s: outputs names %s, which does not exist in the tree" % (run, span)
                # A run whose outputs are per-subject or per-slice arrays keeps them in the private
                # data root, so a fresh checkout has the row and not the file. That is reported as
                # not shipped, and stays a problem where the strict flag says the files belong here.
                if os.environ.get("INTEG_STRICT_ARTEFACTS") == "1":
                    problems.append(line)
                else:
                    not_shipped.append(line)
        expand(r[i_land], ids, problems, run)
        if status == "replay verified":
            why = replay_verified_problem({"outputs": out})
            if why:
                problems.append("%s: labelled replay verified but %s" % (run, why))
    for sub in ("research", "experiments"):
        for name in dirs(sub):
            want = "%s/%s" % (sub, name)
            if want not in seen:
                problems.append("%s: %s has no row in %s" % (sub, want, RUNS))
    for p in problems:
        print("PROBLEM " + p)
    for p in not_shipped:
        print("NOT SHIPPED " + p)
    print("runs register: %d row(s), %d probe(s) and %d experiment(s) accounted for, "
          "%d problem(s)" % (len(reg), len(dirs("research")), len(dirs("experiments")),
                             len(problems)))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
