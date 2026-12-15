# Task 3: the shortcut sheet, and what could actually be filled in

The page's own design asks for a four-column sheet, original / intervention / difference /
score change, filled three times: border edits, masks, intensity controls. One of those
three rows has a measurement behind it. The other two have nothing, and this page draws
them as empty rather than borrowing a result.

That is the finding, not a gap in the write-up: a reader who is told a shortcut was tested
three ways should be able to see which of the three was actually run.

## The sheet

`docs/figures/fig_shortcut_sheet.png`.

- **Border edit.** Measured, from the 28-row delivery: `research/border_auroc_20261213` recomputes
  N51 and N52 from it, 56 values, 0 problems, and the numbers are -0.0282 for a blackout against
  -0.1943 and -0.2992 for a swap. What is not in the tree is the run that produced the delivery.
- **Mask.** Declared, not run: no claim row, no script, no output.
- **Frozen-model donor intervention.** Not run. It needs a mask construction over the export and a
  compositing routine with a self-paste sham, neither of which exists in this tree; the donor
  result the report carries is the score-level rerun in `research/donor_140swap_20261213`, verified
  at 46 values, and the report makes no image-level intervention claim.
- **Intensity control (Gaussian blur).** Run, and the only row that carries numbers.

The intensity row, from `claim_table.csv` V05 and V06 at sigma 6:

| representation | wrong-label transfer | unseen-person AUROC |
| --- | --- | --- |
| brain interior (primary) | 0.950 to 0.495 | 0.758 to 0.747, minus 0.0111 |
| full frame | 0.957 to 0.423 | 0.759 to 0.749, minus 0.0095 |

The transfer fall is the measured part: heavy smoothing removes most of it, and both paired
intervals clear zero. The AUROC cost is the part that has to be read carefully. The change is
minus 0.0111 on the interior with a paired interval of minus 0.0550 to plus 0.0315, and minus
0.0095 on the full frame with an interval of minus 0.0636 to plus 0.0420, so the data are
compatible with a loss of up to 0.055 and 0.064. Preservation needs a tolerance at least that
wide, and the two in the tree are narrower: plus or minus 0.02 AUROC in the pre-registration
(V09), on another panel, and the 0.045 the widened-panel note refers to (V05), which is still
inside the interior interval. So the page reports the change and the interval, and whether the
AUROC is preserved stays open. One step down the blur grid makes that less comfortable rather
than more: at sigma 4 the AUROC cost on the same panel is a real loss on both representations,
both paired intervals excluding zero and both larger than at sigma 6. What holds across the grid
is the transfer fall; the AUROC cost is not robust, and the "almost nothing" reading belongs to
the mildest point on it alone.

A second limit sits under the interior number. The OASIS-1 brain mask is an average of repeat
acquisitions from a single session, so the held-out repeat may have contributed to the mask
that defines the interior. The exact mask input is being traced; until that comes back the
interior effect size is provisional, and if the held-out scan is in the average the number is
rerun or withdrawn. This is a different mask from the sheet's mask row, which is masking the
input as an intervention and was never run.

The three panels beside those numbers are schematics, drawn to no subject's anatomy, and the
canvas says so.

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

It claims that the intensity control was run, that heavy smoothing removes most of the
wrong-label transfer at every point on the blur grid, and that the AUROC cost is small only at the
mildest point on that grid and unresolved as a question: at sigma 4 it is a real loss, the
interval admits a loss several times the observed change at sigma 6, and no tolerance in the tree
is wide enough to call the AUROC preserved. It does not claim that border edits or masks were
tested, it does not treat the interior result as free of the mask's own provenance until the
mask input is traced, and it does not present a covariate baseline as evidence of anything,
because the two covariate numbers have no script behind them.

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
