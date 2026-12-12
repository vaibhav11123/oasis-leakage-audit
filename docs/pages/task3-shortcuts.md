# Task 3: the shortcut sheet, and what could actually be filled in

The page's own design asks for a four-column sheet, original / intervention / difference /
score change, filled three times: border edits, masks, intensity controls. One of those
three rows has a measurement behind it. The other two have nothing, and this page draws
them as empty rather than borrowing a result.

That is the finding, not a gap in the write-up: a reader who is told a shortcut was tested
three ways should be able to see which of the three was actually run.

## The sheet

`docs/figures/fig_shortcut_sheet.png`.

- **Border edit.** Declared, not run. No claim row, no script, no output in the tree.
- **Mask.** Declared, not run, on the same evidence.
- **Intensity control (Gaussian blur).** Run, and the only row that carries numbers.

The intensity row, from `claim_table.csv` V05 and V06 at sigma 6:

| representation | wrong-label transfer | unseen-person AUROC |
| --- | --- | --- |
| brain interior (primary) | 0.950 to 0.495 | 0.758 to 0.747, minus 0.0111 |
| full frame | 0.957 to 0.423 | 0.759 to 0.749, minus 0.0095 |

The tradeoff is the whole point of the row: heavy smoothing removes most of the transfer
and costs almost nothing in unseen-person performance. The three panels beside those
numbers are schematics, drawn to no subject's anatomy, and the canvas says so.

## The baselines

`docs/figures/fig_shortcut_baselines.png`. Matched-cohort comparison, 140 people split in
half, asking whether a rule that never sees an image can predict which people flip.

The canvas plots two bars, because two are the only ones anything computes:

| plotted | value | what backs it |
| --- | --- | --- |
| similarity rule | 0.725 (sensitivity 0.729, specificity 0.721, confusion 102 / 39 / 38 / 101, permutation p below 0.0005) | `claim_table.csv` N23, fixed before any per-subject outcome |
| majority baseline | 0.707 | `claim_table.csv` N24, the rate of always guessing the common outcome |

Named on the canvas but deliberately not drawn: the near-tie rule and the low-confidence
rule, at 0.693 and 0.721. N24's own note is the reason. No script in the delivered packages
or in the tree computes a covariate rule, and no output contains either number; they exist
only in the claim table and the write-up. Drawn as bars they would read as results, and the
caption saying otherwise does not undo what the eye takes first.

Both numbers, kept in prose where they belong: the near-tie rule lands 0.014 below the
majority baseline and the low-confidence rule 0.014 above it. Neither is the shortcut it
was proposed as, and neither has code behind it.

Age and nWBV, which the page's design names, appear nowhere in `claim_table.csv` at all.
No baseline can be drawn for them, and the canvas says that rather than leaving a space a
reader would fill with an assumption.

## What this page does and does not claim

It claims that the intensity control is measured and that its tradeoff is favourable on
the pre-registered bars. It does not claim that border edits or masks were tested, and it
does not present a covariate baseline as evidence of anything, because the two covariate
numbers have no script behind them.

## Evidence

| what | where |
| --- | --- |
| the intensity control's transfer and AUROC | `claim_table.csv` V05, V06 |
| the similarity rule and its confusion counts | `claim_table.csv` N23 |
| the covariate rules and their lack of provenance | `claim_table.csv` N24 |
| the blur unit and the pre-registered bars | `experiments/04_smoothing_tolerance/NOTES_tolerance.md`, V03, V09 |
| the script that draws both canvases | `experiments/04_smoothing_tolerance/fig_shortcuts.py` |

## Regenerating the canvases

    python3 fig_shortcuts.py --root .

The script reads the claim rows it prints and asserts the strings it expects, so a changed
estimate fails the build instead of silently redrawing a panel.
