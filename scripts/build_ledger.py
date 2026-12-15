#!/usr/bin/env python3
"""Build docs/ledger.md: the traceability ledger the first closure ticket asks for.

Every number that appears in the three-page report is carried by a row of
claims/claim_table.csv. This script reads the report, finds the rows those numbers
resolve to, and writes one ledger row per claim: cohort, arm, experimental unit,
metric, numerator, denominator, interval, resampling unit, run id, evidence tier,
the exact output key, and whether the artefact needs authorised data.

    python3 scripts/build_ledger.py            # write docs/ledger.md
    python3 scripts/build_ledger.py --check     # fail if the file is out of date

The prose sections above and below the table are a template in this file, so the
ledger cannot drift from the report: a number added to the report without a row, or
a row whose values change, changes the generated file and fails --check.
"""
import argparse
import csv
import io
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import check_coverage as cc  # noqa: E402  - reuse the report's own tokeniser

OUT = os.path.join(HERE, "docs", "ledger.md")
TABLE = os.path.join(HERE, "claims", "claim_table.csv")
REPORT = os.path.join(HERE, "docs", "submission.md")
CANDIDATE = "7bc5b7c"
EXPORT_SHA = "441c77909d9d6c791bd9e7098786f0dcdac8a744498727763e1c3ecec5c9b3d0"

# The thirteen findings of the first independent review, with the location of the
# fix and the result of checking it. Written here rather than parsed from a message:
# the review arrived as prose, and this is the transcription the ticket asks for.
FINDINGS = [
    ("F1", "Two contradictory CNNs in the same three pages: Table 3 at 0.6744 grouped and Table 4's "
           "third row at 0.7723, both called \"the CNN\".",
     "docs/submission.md, Table 4 caption: the row is named as a different run of the same recipe on "
     "its own folds, 0.7723 against this run's 0.6744, and the deficit is assigned to the run.",
     "Fixed. Second pass confirmed; its residual (one generic \"the CNN\" left in the recalls "
     "sentence) was fixed in 517909c as \"the pooled run\" and \"that run\"."),
    ("F2", "The 0.9565 nearest-neighbour count stated over the 86,437-slice export with no artefact.",
     "docs/submission.md, the count paragraph: now 0.9565 of the 21,167 slices in the "
     "one-series-per-subject dump, and says it is a count on the dump and not on the export.",
     "Fixed. recon_gallery.py could not run here, feat258_compact.npz is not on this box, so the "
     "fallback wording was used. The export-level claim is carried by N89, a fresh run."),
    ("F3", "The opening said the leaky arm was scored on held-out people, which no arm does.",
     "docs/submission.md, first sentence: \"on the same 347 people, scored at patient level\".",
     "Fixed. Second pass confirmed; its residual (\"same folds\" two lines later) was fixed in "
     "517909c as \"on the same five-fold budget\"."),
    ("F4", "Table 4's caption pointed at a file whose L03 and L04 are 0.755 and 0.277.",
     "docs/submission.md, Table 4 caption: now claim rows L03 and L04 and "
     "research/linear_converged_20261215.",
     "Fixed. Second pass confirmed the rows give 0.7666 and 0.2736."),
    ("F5", "The border numbers cited N53, a different claim.",
     "docs/submission.md, the probe paragraph: N52 for the blackout and N51 for the swap, with a note "
     "that the pair is quoted.",
     "Fixed, with one deliberate difference: the sentence says both values are the delivery's arm "
     "means reconciled against its summary's d-values, because the arm means agree with the probe "
     "exactly and it is the summary that was transcribed wrong."),
    ("F6", "\"The only thing that differs between the two arms is the unit of the split\" was false.",
     "docs/submission.md, How it was run: both differences named, the unit of the split and the "
     "stratification, since the subject arm is stratified by class and the image arm is not.",
     "Fixed. Second pass confirmed the contradiction is gone."),
    ("F7", "\"A written spec, a verifier and a registry row for every probe\" was false of N76.",
     "docs/submission.md, How this maps to the brief: narrowed to every probe under research/, with "
     "N76 named as an external run that carries none.",
     "Fixed."),
    ("F8", "Two tables numbered 3.",
     "docs/submission.md, the wrong-label table: Table 5.",
     "Fixed. The rendered PDF was re-read to confirm one Table 3 and one Table 5."),
    ("F9", "The gradient window was called the minimum of the random distribution.",
     "docs/submission.md, the position paragraph: \"inside the lower tail\". "
     "research/window_removal_20261215/README.md: the caveat spec.md already carried is copied in.",
     "Fixed. One of the 200 fold-averaged random draws costs more, at -0.0060."),
    ("F10", "The probe README carried the pre-weakening sentence while spec.md carried the caveat.",
     "research/window_removal_20261215/README.md, the paragraph after the removal table.",
     "Fixed by the same edit as F9."),
    ("F11", "Table 3's caption omitted that the CNN reads every fourth slice.",
     "docs/submission.md, Table 3 caption: every fourth slice, 22,672 of 86,437.",
     "Fixed."),
    ("F12", "The pinned revision carried a PDF pointing one revision further back.",
     "docs/submission.md, the pin. It now names b54ccd527794f7de3cc16a65b90b0f432b0711e8, the "
     "revision that carries every fixed passage.",
     "Resolved by decision, not by rewriting history: the recursion persists by construction, because "
     "a commit cannot contain its own hash. Reviewer's verdict: fixed differently, acceptable."),
    ("F13", "\"Every fit exposes the whole panel\" was wrong for the 5-NN exposure probe.",
     "docs/submission.md, What exposure buys: no model is fitted, the readout is 5-NN.",
     "Fixed."),
]

# Artefacts the report's numbers rest on that are not in the repository, and why.
AUTHORISED = [
    ("the Kaggle 2D slice export", "86,437 slices, 347 patients, sha256 " + EXPORT_SHA,
     "private: the export is not redistributable, so only derived aggregates ship"),
    ("research/cnn_arm_rerun_20261214/results/run1_slice_predictions.csv.gz and probs/",
     "per-slice and per-subject probabilities", "private data root: participant-keyed"),
    ("research/linear_settings_sweep_20261214/results/sweep_subject_predictions.csv.gz",
     "per-subject probabilities", "private data root: participant-keyed"),
    ("research/pooled_oof_20261213/outputs/fold0..4.npz", "per-slice probabilities",
     "private data root: participant-keyed"),
    ("research/path3_out/delivered/scores_per_subject.csv",
     "per-subject vote fractions for 140 subjects",
     "withheld by design; regenerated bit-for-bit in 25 seconds by run.py --out, claim row R07"),
    ("research/window_removal_20261215 checkpoint forward pass",
     "per-slice probabilities under the frozen grouped checkpoints",
     "private data root: participant-keyed"),
]


def git_tracked(path):
    rel = path.split(":", 1)[-1].strip()
    if not rel or "/" not in rel:
        return False
    proc = subprocess.run(["git", "-C", HERE, "ls-files", "--error-unmatch", rel],
                          capture_output=True, text=True)
    return proc.returncode == 0


def resampling(interval, note):
    text = " ".join([interval or "", note or ""]).lower()
    for unit in ("patients", "subjects", "pairs", "slices", "fold-averaged", "draws"):
        if unit in text:
            return unit
    return "not stated in the row"


COUNT = re.compile(r"(?<![\d.])(\d{1,4})\s*(?:of|/)\s*(\d{1,4})(?![\d.])")


def numerator(row):
    """The row's numerator: its own column when filled, else what its text states."""
    if (row.get("numerator") or "").strip():
        return row["numerator"].strip()
    # Only whole numbers count: a decimal such as 0.8703 must not read as 8703 of 0, which is
    # what a loose pattern did on the first pass.
    for text in (row.get("note") or "", row.get("estimate") or "", row.get("interval") or ""):
        for m in COUNT.finditer(text):
            a, b = int(m.group(1)), int(m.group(2))
            if a and b and a <= b:
                return "%d of %d" % (a, b)
    return "not stated in the row"


def evidence_tier(row):
    """Which of the three availability states a row is in.

    These are different claims and the ledger has to say which one a reader is getting:
      aggregate      an artefact in this tree carries the number, and the build re-reads it;
      replay-held    the run package that carries it is listed in provenance/archives.txt and is
                     not in the checkout, so the number is a receipt with an input dependency;
      refit          the number comes from a fresh run whose code ships, and nothing in the tree
                     re-runs it;
      quoted, none   a publication or a row with no artefact, which are not availability states
                     at all and are kept apart from them.
    """
    prov = (row.get("provenance") or "").strip().lower()
    kind = (row.get("source_kind") or "").strip().lower()
    if prov.startswith("path"):
        return "aggregate" if kind != "fresh run" else "refit"
    if prov.startswith("archive"):
        return "replay-held"
    if prov.startswith("quoted"):
        return "quoted"
    if prov.startswith("unsupported"):
        return "none"
    return "none"


def headline_rows():
    text = cc.blank_references(open(REPORT, encoding="utf-8").read())
    text = cc.IDENT.sub(lambda m: " " * len(m.group(0)), text)
    wanted = set()
    for token in cc.tokens(text, drop_citations=True):
        n = cc.norm(token)
        if n in cc.EXEMPT:
            continue
        wanted.add(n)
    rows = list(csv.DictReader(open(TABLE, encoding="utf-8")))
    out = []
    for r in rows:
        blob = " ".join(r.get(f, "") or "" for f in cc.VALUE_FIELDS)
        have = {cc.norm(t) for t in cc.tokens(blob)}
        have |= {h.replace(",", "") for h in have}
        if wanted & have:
            out.append(r)
    return sorted(out, key=lambda r: r["claim_id"])


def table_block(rows):
    head = ("| claim | cohort | arm | unit | metric | numerator | denominator | estimate | interval "
            "| resampling | run | tier | output key | needs authorised data |")
    sep = "|" + "---|" * 14
    lines = [head, sep]
    for r in rows:
        prov = (r["provenance"] or "").strip()
        if prov.startswith("path:"):
            needs = "no" if git_tracked(prov) else "yes, private data root"
        elif prov.startswith("archive:"):
            needs = "no, in the delivered archive"
        else:
            needs = "no artefact"
        cells = [r["claim_id"], r["cohort"], (r["model"] + " / " + r["split"]).strip(" /"),
                 r["level"], r["metric"], numerator(r), r["denominator"], r["estimate"],
                 r["interval"], resampling(r["interval"], r["note"]), r["source_run"],
                 r["source_kind"], r["provenance"] or "none", needs]
        lines.append("| " + " | ".join(c.replace("|", "/").replace("\n", " ") for c in cells) + " |")
    return "\n".join(lines)


def tier_block(rows):
    order = ["aggregate", "replay-held", "refit", "quoted", "none"]
    label = {
        "aggregate": "an artefact in this tree carries the number, and `make check` re-reads it",
        "replay-held": "the run package that carries it is listed in `provenance/archives.txt` and is not in the checkout, so the number is a receipt with an input dependency",
        "refit": "a fresh run whose code ships, which nothing in this tree re-runs",
        "quoted": "a publication, cited rather than recomputed",
        "none": "no artefact, and the row says why",
    }
    counts = {k: 0 for k in order}
    for row in rows:
        counts[evidence_tier(row)] = counts.get(evidence_tier(row), 0) + 1
    lines = ["| tier | what it proves | headline rows |", "| --- | --- | --- |"]
    for k in order:
        lines.append("| %s | %s | %d |" % (k, label[k], counts.get(k, 0)))
    lines.append("")
    lines.append("A passing no-data build is evidence about the aggregate tier only. A row in "
                 "`replay-held` or `refit` needs its named package before it can be checked, and the "
                 "ledger never promotes one tier to another.")
    return "\n".join(lines)


def render():
    rows = headline_rows()
    counts = {}
    for r in rows:
        counts[r["source_kind"]] = counts.get(r["source_kind"], 0) + 1
    tier_line = ", ".join("%d %s" % (n, k) for k, n in sorted(counts.items()))
    no_count = [r for r in rows if (r.get("numerator") or "").startswith("none:")]
    if no_count:
        reasons = {}
        for r in no_count:
            reasons.setdefault(r["numerator"].split("none:", 1)[1].strip(), []).append(r["claim_id"])
        lines = ["%d of the %d headline rows carry no numerator, because no count exists in any artefact "
                 "the repository holds. Each row says which reason applies:" % (len(no_count), len(rows)), ""]
        for reason, ids in sorted(reasons.items(), key=lambda kv: -len(kv[1])):
            lines.append("- %s (%d rows): %s" % (reason, len(ids), ", ".join(ids)))
        missing = "\n".join(lines)
    else:
        missing = "Every headline row carries a numerator."
    findings = "\n".join(
        "| %s | %s | %s | %s |" % (f[0], f[1], f[2], f[3]) for f in FINDINGS)
    authorised = "\n".join("| %s | %s | %s |" % a for a in AUTHORISED)
    return """# Traceability ledger

Generated by `scripts/build_ledger.py` from `claims/claim_table.csv` and
`docs/submission.md`. `make check` regenerates it and fails if the file differs, so a
number added to the report without a row, or a row whose values change, shows up here.

## What is frozen

- **Candidate revision:** `%s`, the commit whose numbers the report and this ledger carry; the
  release commit that ships this file differs from it only in this line and in the rebuilt PDF that
  prints it, so the PDF's link names the revision the numbers were checked at.
- **Pinned evidence revision:** `b54ccd527794f7de3cc16a65b90b0f432b0711e8`, the revision that
  carries every fixed passage of the two review passes.
- **Reviewed revisions, kept separate from the candidate:** `cd1ccd1e4ea4ec43a3e2b86642e0c08fcaf27685`
  (first independent review, thirteen findings) and `543f28fab902b754065c0eb8542eb522005acfe3`
  (second pass, three residues).
- **Export:** Kaggle OASIS-1 2D slice export, 86,437 slices, 347 patients, 1,417 series of 61,
  four CDR classes, sha256 `%s`.
- **Cohorts and splits:** 347 patients for the Kaggle cells; 205 documented OASIS-1 subjects at
  CDR 0 or 0.5 with 70 disjoint pairs, 65 targeted and 75 untouched for the wrong-label work; the
  five-fold split at seed 20261212 drawn twice from one generator, once over images and once over
  subjects, with the subject arm stratified by class and the image arm not. The split's realised
  overlap is claim row N89: 347 of 347 subjects share a slice with their own fold's training set
  under the slice-random split, and 0 of 347 under grouping.

## Arrays and scorers the three-pager rests on

| what | where | needs authorised data |
| --- | --- | --- |
| the ten converged linear per-fold arrays | `research/linear_converged_20261215/` | no, the arrays are retained |
| the linear scorer that regenerates Tables 1 and 2 | `research/linear_converged_20261215/score.py` | no |
| the ten CNN probability arrays, fitted twice | `research/cnn_fresh_20261215/` | no, the arrays are retained |
| the CNN scorer, which fits nothing and reads no image | `research/cnn_fresh_20261215/score.py` | no |
| the exposure curve's 5-NN gallery | `research/exposure_curve_20261215/` | yes, gallery slices |
| the frozen grouped checkpoints and per-slice probabilities | `research/window_removal_20261215/` | yes, participant-keyed |
| the wrong-label per-subject scores | regenerated by `research/path3_out/run.py --out` | yes, the 796 feature arrays |

## Artefacts that need authorised data

| artefact | what it holds | why it is not in the repository |
| --- | --- | --- |
%s

## Evidence tiers: what a reader is getting

%s

## The thirteen findings of the first review

| finding | what it said | where it was fixed | verification |
| --- | --- | --- | --- |
%s

## Headline numbers

Every number in `docs/submission.md`, with the row that carries it. `%d` rows: %s.

%s

## Missing evidence

%s

## Earlier results, kept as research history

Nothing was deleted to make the report true. Results superseded by a later run stay in the tree
under their own run id and their original scope:

- `research/cnn_cancellation_2026-12-12` and the near-zero cancellation it reported: an
  unreconstructed historical result, kept as history and not quoted in the report.
- `research/cnn_rerun_20261213` and `research/cnn_arm_rerun_20261214`: the earlier CNN runs, kept
  with their own numbers.
- `research/border_auroc_20261213`: the 28-row border delivery, whose arm means the report quotes as
  N51 and N52; the run that produced the delivery is not in the tree.
- `research/mask_control_sealed_20261213`: the sealed mask control, whose superseded slice-level
  output is kept under its own name.
- `research/linear_settings_sweep_20261214`: the sixteen-setting sweep against the published arm,
  none reproducing it within 0.005.
- The 95.65 and 99.18 nearest-neighbour figures: historical, on the 21,167-slice dump, with no
  replay evidence. Claim rows N03 and N04, status quoted. They are named where the denominator is
  explicit and are not used as a statement about the export.

## What this ledger does not establish

It is a map, not a proof. A row saying a number came from a file means the file carries it; the
verifiers under `research/` are what check the arithmetic. Verifiers whose inputs are
participant-keyed cannot run in a fresh checkout, because those inputs stay in the private data root;
`make check` names each one under `NOT HERE` with its reason instead of passing it silently.
""" % (CANDIDATE, EXPORT_SHA, authorised, tier_block(rows), findings, len(rows), tier_line,
       table_block(rows), missing)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="fail if docs/ledger.md is out of date")
    a = ap.parse_args()
    text = render()
    if a.check:
        if not os.path.exists(OUT):
            sys.exit("docs/ledger.md does not exist: run python3 scripts/build_ledger.py")
        current = open(OUT, encoding="utf-8").read()
        if current != text:
            sys.exit("docs/ledger.md is out of date: run python3 scripts/build_ledger.py")
        print("ledger: docs/ledger.md matches the claim table and the report")
        return 0
    with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    print("wrote docs/ledger.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
