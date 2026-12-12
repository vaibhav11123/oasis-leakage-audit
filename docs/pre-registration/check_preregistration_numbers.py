#!/usr/bin/env python3
"""Reproduce every number stated in the frozen pre-registration.

This script produces no result that appears in the paper. It reproduces only the
arithmetic and the panel counts inside the pre-registration document, so a reader
can check that document against the public release without trusting either.

Two things it checks:
  1. The Dallas panel counts in section 5 and Appendix A, recomputed from
     ds004856's participants.tsv, plus the sex balance reported there.
  2. The tolerance table in section 7, recomputed from the stated rule
     half-width(N) = 0.06 * sqrt(58 / N), rounded up to the next half-hundredth.

Usage:
    python3 check_preregistration_numbers.py /path/to/participants.tsv
    python3 check_preregistration_numbers.py /path/to/participants.tsv --check-files

participants.tsv is not redistributed. Obtain it from the public release:
    https://s3.amazonaws.com/openneuro.org/ds004856/participants.tsv
Dataset DOI 10.18112/openneuro.ds004856.v1.3.0.

--check-files additionally lists the public bucket and counts T1w images session by
session, which is what fixes the panel size: among people aged 60 or over at wave 1
with MRI at both waves 1 and 2, the table and the server agree exactly at 88. A wider
count of 91 exists over all people aged 60 or over at wave 1; the three extra people
have no wave-2 session.

No data, derived arrays or volumes are written. Standard library only.
"""

import argparse
import csv
import math
import sys
import urllib.request
from collections import Counter, defaultdict

BUCKET = "https://s3.amazonaws.com/openneuro.org"
PREFIX = "ds004856/"


def num(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def read_participants(path):
    with open(path, newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def panel_counts(rows):
    aged = [r for r in rows if num(r.get("AgeMRI_W1")) is not None and num(r["AgeMRI_W1"]) >= 60]
    two = [r for r in aged if num(r.get("AgeMRI_W2")) is not None]
    three = [r for r in aged if num(r.get("AgeMRI_W3")) is not None]
    return aged, two, three


def report_panel(rows):
    aged, two, three = panel_counts(rows)
    print("Dallas ds004856, from participants.tsv")
    print("  participants in table                        %d" % len(rows))
    print("  aged 60+ at wave 1 (AgeMRI_W1 >= 60)         %d" % len(aged))
    print("  ...and with a wave-2 MRI age                 %d   [document: 162]" % len(two))
    print("  ...and with a wave-3 MRI age                 %d   [document: 91]" % len(three))

    sex_three = Counter(r["Sex"] for r in three)
    print("  sex among those with a wave-3 MRI age        %d female, %d male   [Appendix A: 57 and 34]"
          % (sex_three.get("f", 0), sex_three.get("m", 0)))
    sex_two = Counter(r["Sex"] for r in two)
    print("  sex among those with waves 1 and 2           %d female, %d male   [record: 104 and 58]"
          % (sex_two.get("f", 0), sex_two.get("m", 0)))

    mmse = [num(r.get("MMSE_W1")) for r in three if num(r.get("MMSE_W1")) is not None]
    if mmse:
        print("  MMSE at wave 1, min to max                   %g to %g   [document: 26 to 30]" % (min(mmse), max(mmse)))
    ages = [num(r.get("AgeMRI_W1")) for r in three if num(r.get("AgeMRI_W1")) is not None]
    if ages:
        print("  age at wave 1, min to max                    %g to %g" % (min(ages), max(ages)))

    for column, label in (("MRIW1toW2", "wave 1 to wave 2"), ("MRIW1toW3", "wave 1 to wave 3")):
        gaps = [num(r.get(column)) for r in three if num(r.get(column)) is not None]
        if gaps:
            print("  gap %-18s mean %.2f years (%.2f to %.2f, n %d)"
                  % (label, sum(gaps) / len(gaps), min(gaps), max(gaps), len(gaps)))

    print("  NOTE the panel size in the document is 88, defined on the 162 who have MRI at")
    print("       both waves 1 and 2. The 91 above is the wider count over all people aged")
    print("       60+ at wave 1. Re-run with --check-files to see both and the difference.")


def bucket_keys(prefix):
    """Yield every object key under prefix from the public OpenNeuro bucket."""
    token = None
    while True:
        url = "%s/?list-type=2&prefix=%s" % (BUCKET, prefix)
        if token:
            url += "&continuation-token=%s" % urllib.parse.quote(token, safe="")
        with urllib.request.urlopen(url, timeout=60) as response:
            body = response.read().decode("utf-8")
        for key in _extract_keys(body):
            yield key
        token = _extract_tag(body, "NextContinuationToken")
        if not token:
            return


def _extract_keys(body):
    keys, cursor = [], 0
    while True:
        start = body.find("<Key>", cursor)
        if start < 0:
            return keys
        end = body.find("</Key>", start)
        keys.append(body[start + 5:end])
        cursor = end + 6


def _extract_tag(body, tag):
    start = body.find("<%s>" % tag)
    if start < 0:
        return None
    end = body.find("</%s>" % tag, start)
    return body[start + len(tag) + 2:end]


def report_files(rows):
    """Count the files that decide the panel size, scoped to the population it uses.

    The eight-year arm is defined on people aged 60 or over at wave 1 with MRI at both
    waves 1 and 2. Within that population the participant table and the server agree
    exactly: AgeMRI_W3 is non-null for 88 and exactly those 88 hold a wave-3 T1w image.
    A wider count of 91 exists, over all people aged 60 or over at wave 1 regardless of
    wave 2; the three extra people have no wave-2 session and cannot enter a design that
    needs two training acquisitions and a probe.
    """
    print("File-level check, listing the public bucket (sessions are ses-wave1, ses-wave2, ses-wave3)")
    aged, two, three = panel_counts(rows)
    ids162 = {r["participant_id"] for r in two}
    table3 = {r["participant_id"] for r in two if num(r.get("AgeMRI_W3")) is not None}
    wider = {r["participant_id"] for r in three}

    waves = defaultdict(set)
    for key in bucket_keys(PREFIX):
        if not key.endswith("_T1w.nii.gz"):
            continue
        parts = key.split("/")
        subject = next((p for p in parts if p.startswith("sub-")), None)
        session = next((p for p in parts if p.startswith("ses-")), None)
        if subject and session:
            waves[subject].add(session)

    def has(subject, session):
        return session in waves.get(subject, set())

    file3 = {s for s in ids162 if has(s, "ses-wave3")}
    print("  among the %d aged 60+ with MRI at waves 1 and 2:" % len(ids162))
    print("    AgeMRI_W3 non-null in the table        %d" % len(table3))
    print("    wave-3 T1w present on the server       %d   [panel size in the document: 88]" % len(file3))
    print("    the two sets agree exactly             %s" % ("yes" if table3 == file3 else "no"))
    if table3 != file3:
        print("      in the table without a file: %s" % ", ".join(sorted(table3 - file3)))
        print("      with a file but not in the table: %s" % ", ".join(sorted(file3 - table3)))

    outside = sorted(wider - ids162)
    print("  wider count, all 60+ at wave 1 with a wave-3 MRI age: %d" % len(wider))
    if outside:
        print("    outside the 162 because there is no wave-2 session: %s" % ", ".join(outside))
        for subject in outside:
            print("      %-10s has %s" % (subject, ", ".join(sorted(waves.get(subject, []))) or "none"))


def tolerance_table():
    print("Tolerance rule: half-width(N) = 0.06 * sqrt(58 / N), rounded up to 0.005")
    print("  %-6s %-10s %-10s" % ("N", "raw", "rounded"))
    for n in (22, 58, 88, 162, 562):
        raw = 0.06 * math.sqrt(58.0 / n)
        rounded = math.ceil(raw / 0.005) * 0.005
        note = ""
        if n == 58:
            note = "the panel that produced SM-02; observed half-widths 0.047 and 0.061"
        if n == 88:
            note = "the Dallas panel; document states 0.0487 and 0.05"
        if n == 22:
            note = "MIRIAD at about 22 controls"
        if n == 562:
            note = "ADNI back-to-back pairs"
        print("  %-6d %-10.4f %-10.3f %s" % (n, raw, rounded, note))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("participants", help="path to ds004856 participants.tsv")
    parser.add_argument("--check-files", action="store_true",
                        help="also list the public bucket to reproduce the file-level count of 88")
    args = parser.parse_args(argv)

    rows = read_participants(args.participants)
    report_panel(rows)
    print()
    if args.check_files:
        report_files(rows)
        print()
    tolerance_table()
    return 0


if __name__ == "__main__":
    sys.exit(main())
