#!/usr/bin/env python3
"""Check that both write-ups quote the claim table's own census row.

The table carries a summary row whose estimate is the provenance split of the
table itself, counted with that row included. The coverage check proves each
token exists somewhere in the table, which is not enough here: two of the four
census numbers also sit in unrelated rows, so a document that states an older
census still passes coverage. This check takes the estimate out of that row and
requires the exact string in every write-up, so a census that drifts in either
document fails the build.

    python scripts/check_census.py [--table PATH] [--writeup PATH ...]
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_WRITEUPS = ("docs/writeup.md", "docs/writeup-short.md")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--table", default=str(ROOT / "claims/claim_table.csv"))
    ap.add_argument("--writeup", nargs="*", default=None)
    a = ap.parse_args()

    rows = list(csv.DictReader(open(a.table, encoding="utf-8")))
    census = [r for r in rows
              if (r.get("source_kind") or "").strip() == "summary"
              and "unsupported" in (r.get("estimate") or "")]
    if len(census) != 1:
        print(f"FAIL: expected exactly one census row, found {len(census)}")
        return 1
    row = census[0]
    quote = (row["estimate"] or "").strip()

    # The row must also match the table it summarises. Counting here rather than trusting
    # the row is the whole point: a census that can drift from its own table is the same
    # failure shape as a stale path, and it is the first thing an auditor recomputes.
    counts = {"path": 0, "archive": 0, "quoted": 0, "no artefact in repo": 0, "unsupported": 0}
    for r in rows:
        form = (r.get("provenance") or "").strip().split(":", 1)[0]
        if form in counts:
            counts[form] += 1
    expected = "%d path, %d archive, %d quoted, %d no artefact in repo, %d unsupported" % (
        counts["path"], counts["archive"], counts["quoted"], counts["no artefact in repo"],
        counts["unsupported"])
    if not quote.startswith(expected):
        print("FAIL: %s says %r but the table holds %r"
              % (row["claim_id"], quote, expected))
        return 1
    print("%s matches the table: %s" % (row["claim_id"], expected))

    paths = a.writeup or [str(ROOT / p) for p in DEFAULT_WRITEUPS]
    bad = 0
    for p in paths:
        text = Path(p).read_text(encoding="utf-8")
        name = Path(p).name
        if quote in text:
            print(f"{name}: quotes {row['claim_id']} ({quote})")
        else:
            print(f"{name}: FAIL, does not quote {row['claim_id']}'s estimate: {quote}")
            bad += 1
    if bad:
        print(f"{bad} write-up(s) out of step with the census row")
        return 1
    print("both write-ups quote the census row")
    return 0


if __name__ == "__main__":
    sys.exit(main())
