# Probe: oasis_starter_notebook_20261212

Written 2026-12-13, after the notebook was read. Status: reconstructed-after-run. The notebook
is an email attachment, its dataset is not in the tree, and it was never run here: sections 1 to 5
describe the cell that carries the number, and section 6 records what running that cell gives.

## 1. Question

Does the starter notebook that came with the assignment make an image-level split, and is it
70/15/15 at its own seed?

## 2. Eligible population

Every image in the Kaggle export, 86,437 slices in four CDR classes. The notebook's own frame is
image-level: `df` has one row per JPEG and no subject column is used by the split. The class sizes
used here are the Kaggle data card's, which sum to the export's 86,437.

## 3. Statistic

The realised share of rows in train, validation and test when the quoted `make_splits` is run at
`SEED = 0` with `test_size = 0.15` and a second split of the remainder at `0.15 / 0.85`, stratified
by class. Also the number of subjects shared across splits, which the notebook's own TODO asks for
and never computes.

## 4. Decision rule

The row is carried if the cell's parameters are a 70/15/15 image-level split at seed 0 and the
executed cell returns those proportions.

## 5. What would falsify it

A subject column in the split, a test size other than 0.15, a seed other than 0, or realised
proportions away from 70/15/15.

## 6. Declared values

| value | declared | file |
| --- | --- | --- |
| `seed` | 0 | `outputs/split.json` |
| `rows` | 86437 | `outputs/split.json` |
| `train_share` | 0.7 | `outputs/split.json` |
| `val_share` | 0.15 | `outputs/split.json` |
| `test_share` | 0.15 | `outputs/split.json` |
| `params.test_size` | 0.15 | `outputs/split.json` |
| `params.val_size_of_remainder` | 0.176471 | `outputs/split.json` |

## Notes

**What is verified and what is not.** The cell is quoted verbatim from the notebook in
`make_splits_cell.py`, pinned by sha256, and it is the function the row's 70/15/15 comes from. It
was executed here on a frame of 86,437 rows and returned 60,507 / 12,965 / 12,965, exactly
70.00 / 15.00 / 15.00. What is not verified is her run's realised split, because the JPEGs are not
in this tree. scikit-learn is not installed on this box, so the cell's one sklearn call is served
by a shim that reproduces `train_test_split`'s documented behaviour for the arguments the cell
passes; the arithmetic is what is checked, not sklearn's internals.

**The notebook itself is not in this tree.** It is the assignment attachment on the delivery email. This
probe carries its sha256, the email's identifying details and the one function the row depends on,
which is what a reader needs to check the row without republishing her file.

**Why the row matters.** The split is the bug the audit is about: it is random over images, so the
same person appears in train and test, and the notebook's own comment calls it a naive default and
asks the student to decide whether it is valid. That is the first of the assignment's questions.
