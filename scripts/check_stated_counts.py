#!/usr/bin/env python3
"""A document that states a count has to state the right one.

Three documents said the claim table held 237 rows and two said 212 while it held 250, and one said
the tree held 19 research probes while it held 21. None of those numbers had a row behind it, which
is why nothing caught them: the coverage check runs the other way, from a number in the write-up to a
row. This runs from a stated count to the thing it counts.

Three counts are checked, because they are the ones a reader meets and the ones that drift whenever
someone adds a row or a probe:

- the claim table's row count, on any line that also names the claim table;
- the number of rows whose artefact does not exist, in the sentence both write-ups and the census
  note use to break that group down;
- the research probe count, on any line that states a number of probes.

A count can also be spelled rather than written in digits. The submission said "Twenty-one probes in
research/" while the tree held twenty-four, and nothing caught it, because the pattern wanted digits.
The word form is checked for the probe count only, and only on a line that names research/: a general
word-to-digit pass would fire on ordinary prose such as "one row" or "two folds", and an experiment
README saying "all three probes" counts its own folder rather than the repository.

`CHANGES.md` is exempt: it is a dated record, and its old counts are true statements about the tree
as it was.

    python3 scripts/check_stated_counts.py            # exit 1 on any stale count
"""
from __future__ import annotations

import csv
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXEMPT_FILES = {"CHANGES.md"}

ROWS = re.compile(r"(\d[\d,]*)\s+rows\b")
TABLE_OF = re.compile(r"table of (\d[\d,]*) rows\b")
NUM_EXISTS = re.compile(r"(\d[\d,]*)\s+a number that exists\b")
PROBES = re.compile(r"(\d[\d,]*)\s+(?:registered\s+)?probes\b")
# Spelled counts, one to ninety-nine, hyphenated or spaced: "twenty-one probes", "twenty four probes".
_UNITS = ("one two three four five six seven eight nine").split()
_TEENS = ("ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen").split()
_TENS = ("twenty thirty forty fifty sixty seventy eighty ninety").split()
WORD_NUMBERS = {w: i + 1 for i, w in enumerate(_UNITS)}
WORD_NUMBERS.update({w: 10 + i for i, w in enumerate(_TEENS)})
for _i, _t in enumerate(_TENS):
    WORD_NUMBERS[_t] = 10 * (_i + 2)
    for _j, _u in enumerate(_UNITS):
        WORD_NUMBERS[_t + "-" + _u] = 10 * (_i + 2) + _j + 1
SPELLED_PROBES = re.compile(
    r"\b(" + "|".join(sorted(WORD_NUMBERS, key=len, reverse=True)) + r")\s+(?:registered\s+)?probes\b",
    re.I)
_HYPHENATE = re.compile(
    r"\b(" + "|".join(_TENS) + r")[\s-]+(" + "|".join(_UNITS) + r")\b", re.I)
NAMES_TABLE = ("claim_table", "claim table")
# A stated count is about the claim table when it sits close to the table's name. Without this the
# check also fires on the OASIS-1 clinical workbook's 436 rows, which a line can mention in the same
# breath as the claim table while counting something else entirely.
NEAR = 60


def claim_rows() -> int:
    with open(os.path.join(ROOT, "claims", "claim_table.csv"), encoding="utf-8") as fh:
        return sum(1 for _ in csv.DictReader(fh))


def probe_count() -> int:
    n = 0
    for name in sorted(os.listdir(os.path.join(ROOT, "research"))):
        if name.startswith((".", "_")):
            continue
        path = os.path.join(ROOT, "research", name)
        if os.path.isdir(path) and os.path.exists(os.path.join(path, "spec.md")):
            n += 1
    return n


def documents() -> list[str]:
    out = []
    for path in glob.glob(os.path.join(ROOT, "**", "*.md"), recursive=True):
        rel = os.path.relpath(path, ROOT)
        if rel in EXEMPT_FILES or rel.startswith("docs/build/"):
            continue
        out.append(path)
    return sorted(out)


def main() -> int:
    rows, probes = claim_rows(), probe_count()
    with open(os.path.join(ROOT, "claims", "claim_table.csv"), encoding="utf-8") as fh:
        forms = [(r.get("provenance") or "").strip().split(":", 1)[0] for r in csv.DictReader(fh)]
    # The write-ups and the census note both say "N a number that exists and was run", naming the
    # unsupported row (N24) separately after it, so N is the no-artefact count. That sentence went
    # stale in the same way the census did.
    number_exists = forms.count("no artefact in repo")
    problems = []
    for path in documents():
        rel = os.path.relpath(path, ROOT)
        with open(path, encoding="utf-8", errors="replace") as fh:
            for lineno, line in enumerate(fh, 1):
                low = line.lower()
                spans = []
                for name in NAMES_TABLE:
                    spans += [(m.start(), m.end()) for m in re.finditer(re.escape(name), low)]
                for m in ROWS.finditer(line):
                    near = any(start - NEAR <= m.end() and m.start() <= end + NEAR for start, end in spans)
                    if not near:
                        continue
                    stated = int(m.group(1).replace(",", ""))
                    if stated != rows:
                        problems.append(f"{rel}:{lineno} states {stated} claim rows; the table holds {rows}")
                for m in TABLE_OF.finditer(line):
                    stated = int(m.group(1).replace(",", ""))
                    if stated != rows:
                        problems.append(f"{rel}:{lineno} states a table of {stated} rows; the table holds {rows}")
                for m in NUM_EXISTS.finditer(line):
                    stated = int(m.group(1).replace(",", ""))
                    if stated != number_exists:
                        problems.append(f"{rel}:{lineno} states {stated} numbers that exist; the table holds {number_exists}")
                for m in PROBES.finditer(line):
                    stated = int(m.group(1).replace(",", ""))
                    if stated != probes:
                        problems.append(f"{rel}:{lineno} states {stated} probes; the tree holds {probes}")
                # A spelled count is checked only where the line names research/, because an
                # experiment README saying "all three probes" counts the probes inside its own
                # folder, not the repository's. A repository-wide claim names the directory.
                if "research/" in low:
                    for m in SPELLED_PROBES.finditer(_HYPHENATE.sub(r"\1-\2", line)):
                        stated = WORD_NUMBERS[m.group(1).lower()]
                        if stated != probes:
                            problems.append(f"{rel}:{lineno} states {stated} probes in words; the tree holds {probes}")
    print(f"stated counts: {rows} claim rows, {probes} research probes, "
          f"{len(problems)} statement(s) out of step")
    for p in problems:
        print("  STALE " + p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
