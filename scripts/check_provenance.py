"""Check the claim table's provenance column.

Every row names where its artefact lives, in one of five forms:

    path:<relpath>        a file in this repository, which must exist
    archive:<name>        a delivered run package, listed in provenance/archives.txt
    quoted:<citation> | <locator>
                          an external source that states the number: a paper, a release
                          note, a document with a page number. The citation and the locator
                          are both required, because a citation without a locator is a
                          reading list rather than provenance
    no artefact in repo:<name>; <what is missing>
                          a number that exists and was run, whose script with the exact
                          settings is not in this repository, so a reviewer cannot
                          regenerate it here; counted and printed, never silently
                          accepted. The sentence after the semicolon says what is
                          missing and why
    unsupported           no artefact exists behind the number

An unsupported row may not also carry a path or an archive. A row whose provenance
is blank fails. This is the check that would have caught a row whose numbers existed
only in the table and in the paper.
"""
from __future__ import annotations

import csv
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# The table has one copy in this tree, at claims/claim_table.csv, the path the spec names.
TABLE = ROOT / "claims/claim_table.csv"
ARCHIVES = ROOT / "provenance" / "archives.txt"

FORMS = ("path", "archive", "quoted", "no artefact in repo", "unsupported")


def main() -> int:
    rows = list(csv.DictReader(TABLE.open()))
    if not rows:
        print("FAIL: empty claim table")
        return 1
    if "provenance" not in rows[0]:
        print("FAIL: no provenance column")
        return 1
    archives = set()
    if ARCHIVES.exists():
        archives = {ln.strip() for ln in ARCHIVES.read_text().splitlines()
                    if ln.strip() and not ln.startswith("#")}
    problems, counts, no_artefact, quoted = [], Counter(), [], []
    for r in rows:
        cid, prov = r["claim_id"], (r.get("provenance") or "").strip()
        if not prov:
            problems.append(f"{cid}: blank provenance")
            continue
        form, _, value = prov.partition(":")
        if form not in FORMS:
            problems.append(f"{cid}: unknown form {form!r}")
            continue
        counts[form] += 1
        if form == "path":
            if not (ROOT / value).exists():
                problems.append(f"{cid}: path does not exist: {value}")
        elif form == "archive":
            if value not in archives:
                problems.append(f"{cid}: archive not listed in provenance/archives.txt: {value}")
        elif form == "quoted":
            citation, sep, locator = value.partition(" | ")
            if not citation.strip() or not sep or not locator.strip():
                problems.append(f"{cid}: quoted needs a citation and a locator, "
                                f"as quoted:<citation> | <locator>")
            quoted.append(f"{cid}: {value}")
        elif form == "no artefact in repo":
            if not value:
                problems.append(f"{cid}: no artefact in repo with no name")
            name, sep, why = value.partition("; ")
            if not sep or not why.strip():
                problems.append(f"{cid}: no artefact in repo needs one sentence saying "
                                f"what is missing, as no artefact in repo:<name>; "
                                f"<what is missing>")
            no_artefact.append(f"{cid}: {value}")
        elif form == "unsupported":
            if ":" in prov or value:
                problems.append(f"{cid}: unsupported row carries a location")
    print(f"{len(rows)} rows; provenance forms: " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())))
    for line in quoted:
        print(f"  QUOTED      {line}")
    for line in no_artefact:
        print(f"  NO ARTEFACT {line}")
    for p in problems:
        print(f"  PROBLEM     {p}")
    if problems:
        print(f"{len(problems)} provenance problems")
        return 1
    print("all provenance resolves")
    return 0


if __name__ == "__main__":
    sys.exit(main())
