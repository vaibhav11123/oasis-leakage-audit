# oasis_starter_notebook_20261212

The starter notebook that came with the assignment, and the split it makes.

## What it is

`OASIS1 starter notebook.ipynb`, 11,009 bytes, sha256
`bf84556255ed98e7878e717d8cd215d8e21c785bac6745b166f818565ac10e0d`, attached to the email from
sheethal.bhat@fau.de, subject "FW: Summer internship in FAU Pattern Recognition Lab - Internship
Task", 11 Dec 2026 20:43 +0100, message id `1a266a21d197e56d`, part 1. The notebook is not
redistributed here because it is hers; `make_splits_cell.py` is the one function the claim row
depends on, quoted verbatim and pinned.

## What it does

Cell 7 is the split, and the notebook calls it "the most important cell in this notebook". It is
`train_test_split` over the image frame, stratified by class, `test_size=0.15`, then the remainder
split again at `0.15 / 0.85`, at `SEED = 0`. The cell's own docstring says "NAIVE DEFAULT: random
split over images. Is this ok? (TODO)", and a comment asks the student to count how many subjects
appear in more than one split.

Run at its own seed on the export's 86,437 rows it returns 60,507 / 12,965 / 12,965, which is
70.00 / 15.00 / 15.00. That is the row N01's number, and the subject-leak the audit is about.

## What it cannot claim

Her run's realised split. The 86,437 JPEGs are not in this tree, and scikit-learn is not installed
on this box, so the cell's one sklearn call runs through a shim with the same contract. What is
verified is the cell's parameters and the split arithmetic.
