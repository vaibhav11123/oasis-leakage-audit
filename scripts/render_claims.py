#!/usr/bin/env python3
"""Render the claim table as one anchored page, so every claim row has a stable link.

Reads   claims/claim_table.csv
Writes  docs/claims.md

Each row becomes a `### <id>` heading, which gives the row a fragment anchor (`#l01`) that
survives re-rendering, so a caption, a README line and a page can all point at the same
destination. The page is generated, never hand-edited: `--check` fails the build when the
render is out of date with the CSV.
"""
import argparse
import csv
import os
import re
import sys

FIELDS = [
    ("outcome", "outcome"),
    ("cohort", "cohort"),
    ("denominator", "denominator"),
    ("estimate", "estimate"),
    ("interval", "interval"),
    ("note", "note"),
]
ORDER = {"L": 0, "T": 1, "C": 2, "P": 3, "M": 4, "V": 5, "N": 6, "I": 7, "D": 8, "O": 9,
         "E": 10, "S": 11, "F": 12, "X": 13}


def key(cid):
    m = re.match(r"([A-Z]+)(\d+)", cid)
    return (ORDER.get(m.group(1), 99), int(m.group(2))) if m else (99, 0)


def render(root):
    with open(os.path.join(root, "claims", "claim_table.csv"), newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    out = [
        "# Claim table, one row per anchor",
        "",
        "Generated from `claims/claim_table.csv` by `scripts/render_claims.py`; %d rows." % len(rows),
        "Every row is a heading, so `#l01` and `#v05` are stable links to that row. Do not edit",
        "this page: edit the CSV and run `make claims`.",
        "",
    ]
    for r in sorted(rows, key=lambda r: key(r["claim_id"])):
        cid = r["claim_id"].strip()
        out.append("### " + cid)
        out.append("")
        for label, col in FIELDS:
            val = (r.get(col) or "").strip()
            if val:
                out.append("- **%s**: %s" % (label, val))
        src = ", ".join(x for x in ((r.get("source_run") or "").strip(),
                                    (r.get("source_kind") or "").strip()) if x)
        if src:
            out.append("- **source**: " + src)
        if (r.get("checkable") or "").strip():
            out.append("- **checkable here**: " + r["checkable"].strip())
        if (r.get("provenance") or "").strip():
            out.append("- **provenance**: " + r["provenance"].strip())
        if (r.get("where") or "").strip():
            out.append("- **paper**: section " + r["where"].strip())
        out.append("")
    return "\n".join(out).rstrip() + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    text = render(a.root)
    path = os.path.join(a.root, "docs", "claims.md")
    if a.check:
        if not os.path.exists(path):
            print("docs/claims.md is missing; run make claims-page")
            return 1
        if open(path, encoding="utf-8").read() != text:
            print("docs/claims.md is out of date with claims/claim_table.csv; run make claims-page")
            return 1
        print("claims render: current")
        return 0
    open(path, "w", encoding="utf-8").write(text)
    print("wrote", path, len(text.splitlines()), "lines")
    return 0


if __name__ == "__main__":
    sys.exit(main())
