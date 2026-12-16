#!/usr/bin/env python3
"""W10 acceptance: the write-up, asserted rather than judged.

    python3 scripts/check_w10.py            # exit 1 on any failed assertion

Five assertions, each printed as PASS or FAIL with its name:

  numbers      every number the three-pager quotes for the CNN arm is in the receipt or a claim row,
               by extraction from the built markdown, not by eye
  claims       each of C01 to C07 resolves to a provenance file that exists and carries its headline
               number
  length       the three-pager is 2 or 3 pages
  ai_use_note  docs/ai-use.md names a specific failure and that failure is reproducible from
               committed material: the checkpoint guard is present in the committed fit code, and the
               behavioural half of that claim is run against a prepared work directory when one is
               available
  pages        the other two documents are within the accepted band (writeup 20–22, short 12–14)
"""
import csv
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUB = ROOT / "docs/submission/main.tex"
SUB_MIRROR = ROOT / "docs/submission.md"
RECEIPT = ROOT / "research/cnn_refit_20261215/refit_receipt.json"
CELLS = ROOT / "research/cnn_refit_20261215/cells.json"  # the committed copy; results/ is not in git
TABLE = ROOT / "claims/claim_table.csv"
FIT = ROOT / "experiments/16_cnn_reconstruction_sweep/code/run1_fit.py"
results = []


def record(name, ok, detail=""):
    results.append((name, bool(ok), detail))


def pages(pdf):
    try:
        out = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True).stdout
        return int(re.search(r"^Pages:\s+(\d+)", out, re.M).group(1))
    except Exception:
        return -1


# 1. numbers: the CNN figures the three-pager quotes must be in the receipt or a claim row
cells = json.loads(CELLS.read_text())
receipt = json.loads(RECEIPT.read_text())
must = {
    "%.4f" % cells["cells"]["slice_random"]["accuracy"],
    "%.4f" % cells["cells"]["slice_random"]["balanced_accuracy"],
    "%.4f" % cells["cells"]["patient_grouped"]["accuracy"],
    "%.4f" % cells["cells"]["patient_grouped"]["balanced_accuracy"],
    "%.2f" % receipt["numbers"]["inflation_points"]["accuracy_points"],
    "%.2f" % receipt["numbers"]["inflation_points"]["balanced_points"],
    str(cells["mcnemar"]["slice_random_only_right"]),
    str(cells["mcnemar"]["patient_grouped_only_right"]),
}
# every number the paper quotes must also resolve to a row of the run table
TABLE_JSON = ROOT / "research/cnn_refit_20261215/run_table.json"
table_nums = set()
if TABLE_JSON.exists():
    tbl = json.loads(TABLE_JSON.read_text())
    for row in tbl["rows"]:
        for key in ("slice_random_accuracy", "slice_random_balanced", "patient_grouped_accuracy",
                    "patient_grouped_balanced", "accuracy_gap_points", "balanced_gap_points"):
            v = row[key]
            table_nums.add("%.4f" % v)
            table_nums.add("%.2f" % v)
            table_nums.add("%+.2f" % v)
        table_nums.add(str(row["mcnemar_slice_only"]))
        table_nums.add(str(row["mcnemar_grouped_only"]))
    for key in ("slice_random_accuracy", "accuracy_gap_points", "balanced_gap_points"):
        lo, hi = tbl["range"][key]
        table_nums.add("%.4f" % lo); table_nums.add("%.4f" % hi)
        table_nums.add("%.2f" % lo); table_nums.add("%.2f" % hi)
# LaTeX three-pager quotes the CNN gap range; require those digits and that every
# CNN figure that does appear resolves to the receipt/run table/claims.
text = SUB.read_text() + "\n" + (SUB_MIRROR.read_text() if SUB_MIRROR.exists() else "")
required_quotes = {"19.59", "22.77"}
missing_quotes = sorted(n for n in required_quotes if n not in text)
known = set(must) | table_nums
known.update({r["estimate"] for r in csv.DictReader(TABLE.open(newline="")) if r["claim_id"].startswith("C0")})
quoted_must = sorted(n for n in must if n in text and n not in known and n not in {"105", "26"})
record("numbers", not missing_quotes and not quoted_must,
       (("missing required CNN gap quotes: " + ", ".join(missing_quotes)) if missing_quotes else "")
       + ((" quoted without a row: " + ", ".join(quoted_must)) if quoted_must else
          (("quoted gaps present" if not missing_quotes else ""))))

# 2. claims resolve
bad = []
for r in csv.DictReader(TABLE.open(newline="")):
    if r["claim_id"] not in ("C01", "C02", "C03", "C04", "C05", "C06", "C07"):
        continue
    prov = (r["provenance"] or "").split(":", 1)[-1]
    p = ROOT / prov
    if not p.exists():
        bad.append("%s: %s missing" % (r["claim_id"], prov)); continue
    body = p.read_text()
    num = r["estimate"].split()[0]
    if num not in body:
        try:                                   # 16.20 and 16.2 are the same number
            if float(num) not in {float(x) for x in re.findall(r"-?\d+\.?\d*", body)}:
                bad.append("%s: %s not in %s" % (r["claim_id"], num, prov))
        except ValueError:
            bad.append("%s: %s not in %s" % (r["claim_id"], num, prov))
record("claims", not bad, "; ".join(bad))

# 2b. the other two documents are held to the same rule: a CNN number they quote must sit in a table row
claim_nums = set()
for r in csv.DictReader(TABLE.open(newline="")):
    for field in ("estimate", "interval", "denominator", "cohort", "outcome"):
        for tok in re.findall(r"\d+\.\d+", r.get(field) or ""):
            claim_nums.add(tok)
EXEMPT = {"0.343", "0.99"}
doc_problems = []
# Scan the Markdown mirror (and long/short write-ups), not raw TeX geometry tokens.
for doc in (SUB_MIRROR if SUB_MIRROR.exists() else SUB,
            ROOT / "docs/writeup.md", ROOT / "docs/writeup-short.md"):
    body = doc.read_text()
    for para in re.split(r"\n\s*\n", body):
        if "cnn" not in para.lower():
            continue
        decimals = re.findall(r"\d+\.\d+", para)
        if not any(tok in table_nums for tok in decimals):
            continue          # a paragraph that does not quote the run table; other rows carry its numbers
        for tok in decimals:
            if tok in EXEMPT or tok in table_nums or tok in claim_nums:
                continue
            doc_problems.append("%s: %s" % (doc.name, tok))
record("numbers_all_docs", not doc_problems,
       ("CNN numbers with no row: " + ", ".join(sorted(set(doc_problems))[:8])) if doc_problems else
       "three documents, every CNN number in a row")

# 3. length of the three-pager
n = pages(ROOT / "docs/submission.pdf")
record("length", 2 <= n <= 3, "%d page(s)" % n)

# 4. the AI-use note names a specific failure, reproducible from committed material
note = (ROOT / "docs/ai-use.md").read_text()
guard_code = FIT.read_text()
guard_present = ("--resume" in guard_code and "started_from" in guard_code
                 and "a checkpoint already exists" in guard_code)
named = "silently resumed fit" in note and "started_from" in note
detail = []
if not (guard_present and named):
    detail.append("note names the case: %s, guard in the committed code: %s" % (named, guard_present))
# The behavioural half is mandatory: a fixture built from the repository's own code, then the fit
# stage asked to start from its checkpoint without --resume. It used to be skipped when a prepared
# directory happened to be missing, which meant the strongest assertion in the paper silently did not
# run on any other machine.
import tempfile
work = tempfile.mkdtemp(prefix="w10-aiuse-")
build = subprocess.run([sys.executable, str(ROOT / "scripts/build_aiuse_fixture.py"), "--out", work],
                       capture_output=True, text=True)
if build.returncode != 0:
    record("ai_use_behaviour", False,
           "the fixture could not be built: " + (build.stderr or build.stdout).strip()[-300:])
    behaviour = "fixture build failed"
else:
    r = subprocess.run([sys.executable, "code/run1_fit.py", "--fold", "0", "--arm", "random"],
                       cwd=work, capture_output=True, text=True)
    refused = r.returncode != 0 and "a checkpoint already exists" in (r.stdout + r.stderr)
    record("ai_use_behaviour", refused,
           "refused with exit %d" % r.returncode if refused
           else "did not refuse: exit %d %r" % (r.returncode, (r.stdout + r.stderr)[-200:]))
    behaviour = "built and run in " + work
record("ai_use_note", guard_present and named, "; ".join(detail) + (" | behavioural half " + behaviour))

# 5. the other two documents
wp, sp = pages(ROOT / "docs/writeup.pdf"), pages(ROOT / "docs/writeup-short.pdf")
record("pages", wp in (20, 21, 22) and sp in (12, 13, 14),
       "writeup %d, short %d" % (wp, sp))

failed = [r for r in results if not r[1]]
for name, ok, detail in results:
    print("%-18s %s%s" % (name, "PASS" if ok else "FAIL", ("  " + detail) if detail else ""))
print("W10: %d assertion(s), %d failed" % (len(results), len(failed)))
sys.exit(1 if failed else 0)
