# The images: what position carries, and what input carries

Two questions, and this page is the record behind both. Where in the stack does the result
change, and which part of the input can carry the shortcut. The two canvases that draw them
are `docs/pages/task2-slice-position.md` and `docs/pages/task3-shortcuts.md`; this page is the
appendix that says what each one can and cannot settle, and it links sideways to them rather
than repeating their figures.

Line numbers are as of the reviewed snapshot `d7a3772`; paths are relative to the repository
root. No scan, slice or per-subject row appears on this page or in either canvas: the export
is under a data use agreement and `docs/data-availability.md` says what that costs.

<a id="slice-position"></a>

## Slice position

The export puts every series on the same 16-position grid, every fourth slice of the 61-slice
span, so an index is a grid slot and not a registered anatomical position. Every position
holds the same 1,417 slices from the same 347 subjects (P01), which is what makes a curve
along that axis a like-for-like comparison.

Position is real and it is second order. On the CNN reconstruction sweep's arm, whose per-slice
export stays in the run archive, accuracy runs 0.625 to 0.716 under grouping and 0.740 to 0.805
under the leaky split: spreads of 9.1 and 6.4 points. On the linear arm, whose export carries
all 61 positions, the paired gap between the splits restricted to one position runs from +0.055
at position 160 to +0.147 at 120, and all 61 paired intervals exclude zero (P04, P05). Against
the split's own movement on the same export, 10.4 points of accuracy and 32.9 of balanced
accuracy (L10, L11), position is not the leak.

The attribution curve that belongs beside it, mass by position decile at 0.089 to 0.108 with
no empty slices, is quoted from the research map (M06). No run in this tree computes it.

What the filename proves, what geometry confirms, and what still needs anatomy:

- **The filename** proves a slice index within a series and nothing else. `slice_index` is the
  export's own column, and where `session` and `series` are present the slice key is those
  three joined, so a row can be traced back to the acquisition it came from.
- **The geometry** confirms that the declared midpoint mapping is internally consistent:
  median mask bounds at indices 43 to 214, and export positions 115 to 152 mapping inside
  them (P18). It does not confirm that index 132 lands on the same anatomy in two people.
- **The anatomy** would need a real side-by-side of two scans at the same index, which is
  withheld under the data-availability rule. Both stacks on the canvas are drawn schematics,
  to no subject's anatomy, and the canvas says so on its face.

The reported tie spread, 30 to 35 indices, is a research-map export observation (P19) and is
quoted rather than recomputed.

<a id="shortcut-controls"></a>

## Shortcut controls

The design asks for a sheet with three interventions: a border edit, a mask, and an intensity
control. One of the three was run.

| intervention | state | what backs it |
| --- | --- | --- |
| intensity control, Gaussian blur | run | V05, V06, and the pre-registered bars in V09 |
| border edit | declared, never run | no claim row, no script, no output |
| brain mask | declared, never run | no claim row, no script, no output |

The intensity row is the one with numbers. On the brain interior, wrong-label transfer falls
from 0.950 to 0.495; on the full frame the same blur takes it from 0.957 to 0.423 (V05, V06).
Unseen-person AUROC moves from 0.758 to 0.747, a change of minus 0.0111 with a paired interval of
minus 0.0550 to plus 0.0315, and from 0.759 to 0.749, minus 0.0095 with an interval of minus
0.0636 to plus 0.0420.

That interval decides how much the small change is worth. The point estimate is 0.011; the
interval says the data are compatible with a loss of up to 0.055 on the interior and 0.064 on the
full frame. Calling the AUROC preserved therefore needs a tolerance fixed in advance and at least
that wide, and the tree holds two, neither of which reaches it: the pre-registered band is plus or
minus 0.02 AUROC (V09), which belongs to the Route A panel rather than to this one and is narrower
than either interval, and the widened-panel run's own note refers to a 0.045 tolerance (V05),
which still sits inside the interior interval's lower bound. On the tolerances that exist here,
whether unseen-person AUROC survives the blur is open rather than answered. What the row does
support is the transfer fall, whose intervals clear zero by a wide margin: minus 0.534 to minus
0.386 on the interior, minus 0.607 to minus 0.467 on the full frame.

One provenance limit sits under the interior number. The OASIS-1 brain mask is an average of
repeat acquisitions from a single session, so the held-out repeat may itself have contributed to
the mask that defines the interior, in which case the interior result is not free of the held-out
scan. The trace of the exact mask input is in progress and not reported here. Until it lands the
interior effect size above is provisional; if it shows the held-out acquisition in the average,
the number is rerun or withdrawn. This mask is not the sheet's mask row: that row is masking the
input as an intervention, which was declared and never run. The two share a word and nothing
else, and the concern above is about the interior measurement, not about the unrun row.

Two rows of the research map describe a masking comparison, 0.138 inflation without a mask
against 0.133 with one (M08), and head geometry at 0.35 to 0.42 balanced accuracy against 0.25
chance (M07). Nothing in this tree produces either number: M08 in particular describes a mask
run that the Task 3 page records as declared and not run. The two disagree, the row stays
unverified, and the page draws the mask row as declared-not-run rather than filling it from the map.

The baselines belong with the controls, because a rule that never sees an image is the honest
floor for a shortcut claim. On a matched cohort of 140 people split in half, the similarity
rule reaches 0.725 accuracy against a 0.707 majority baseline (N23, N24). Two further rules the
page's design names, near-tie and low-confidence, appear in the claim table at 0.693 and 0.721
and have no script behind them anywhere, so the canvas names them and does not draw them.

The per-slice intensity maxima of 221 to 255 (D22) come from the delivered run; the JPEGs they
were measured on are not in this tree, so they are quoted and not recomputed here.

## What ships, and what cannot

- **No images, at any resolution.** Not a slice, not a stack, not a rendering of one.
- **No per-slice rows.** The one per-slice artefact that leaves the run archive is an aggregate
  table, 32 rows of position by split with slice counts, subject counts and the metrics, which
  carries no subject identifier and no per-slice label.
- **No anatomical claim.** Every stack, strip and panel on the two canvases is a schematic, and
  each canvas says so.

## Evidence

| what | where |
| --- | --- |
| support behind each position | `claim_table.csv` P01 |
| the paired gap by position, and its intervals | `claim_table.csv` P04, P05 |
| the single-position and band accuracies | `claim_table.csv` P02, P03, P06 to P16 |
| leave-one-position-out change in the margin | `claim_table.csv` P17 |
| the declared midpoint mapping | `claim_table.csv` P18 |
| the linear arm's position curves, both splits | `results/slice_position.csv`, `results/slice_position_bands.csv` |
| the CNN sweep's aggregate table, not in this tree | `results/position_curve.csv`, derived from the run archive |
| attribution mass by decile, quoted | `claim_table.csv` M06 |
| the intensity control and the pre-registered bars | `claim_table.csv` V05, V06, V09 |
| the masking comparison the map carries, unverified | `claim_table.csv` M08 |
| head geometry, quoted | `claim_table.csv` M07 |
| the similarity rule and the majority baseline | `claim_table.csv` N23, N24 |
| the canvases and their scripts | `docs/pages/task2-slice-position.md`, `docs/pages/task3-shortcuts.md` |
