# The border, the shell, and what the probe can and cannot separate

The question this page answers is whether the model's shortcut sits in the part of the image
outside the brain. The short answer is that it sits in a ring that is partly brain, and that
this instrument cannot separate the two contributions. Everything below is on the
balanced-accuracy frame, which is the frame section 1 already uses for this cohort.

## The transform is not the problem

Before any anatomical reading: the export slice index is the native slice index at offset
zero. Normalised cross-correlation is 0.987 to 0.992 at indices 100, 130 and 145 across six
subjects, neighbouring indices are clearly worse, and mpr-1 through mpr-4 each match their own
native series at 0.988 to 0.989. So a slice index can be trusted to name the slice it came
from. Whatever fails below fails anatomically, not technically.

## Six regions on the balanced-accuracy frame

The panel is 266 / 58 / 21 / 2, so chance on balanced accuracy is 0.25 and the majority
baseline of 0.7666 is the wrong denominator for this question. Read on raw accuracy against
that baseline, no arm beats it and the reading is that the model uses nothing; that framing was
the error. On the right frame every border arm clears chance:

| region | balanced accuracy | interval |
| --- | --- | --- |
| full frame | 0.2827 | [0.255, 0.319] |
| borderfull | 0.2755 | [0.256, 0.299] |
| ring | 0.2727 | [0.254, 0.296] |
| interior | 0.2640 | [0.248, 0.285] |
| silhouette | 0.2588 | [0.243, 0.278] |
| outside the head | 0.2462 | [0.242, 0.249] |

Only the outside-the-head interval excludes chance, and it excludes it downward. Every
interval here is class-stratified: with two Moderate subjects, unstratified resampling can drop
the class entirely and average its recall as zero, which is the defect L04 records, so the
earlier unstratified intervals are superseded rather than quoted.

## The donor swap, and the blackout trap

The primary result is the donor swap on the class-weighted refit: swapping a border between a
same-label and an opposite-label donor moves the own-class score by **minus 0.299**
[-0.318, -0.276], with 93.4 per cent of subjects moving negative, against **minus 0.1943**
[-0.208, -0.179] on the original model. Decisions follow the donor's class, 0.784 against 0.354.

The trap is the blackout. Blacking out the border moves the score by only **minus 0.028**
[-0.045, -0.006], far less than the donor swap moves it on either model. A blackout-only design
would have concluded that the model barely uses the border. The two are different edits against
different references, so the comparison is a direction and not a ratio, and the gap between them
is itself informative: a blackout removes the information without replacing it, so the model falls
back on what is left, and the probe
understates how much the region is used.

## What the shell is

The retained ring is not a brain-free region, and the measurement says so. The ring is
28.3 per cent grey or white matter, range 0.230 to 0.356; CSF 14.2 per cent; scalp, skull and
muscle 58.0 per cent. The deciding number is that 27.2 per cent of all the grey and white
matter in a slice lies inside the ring, range 23.9 to 31.3, against 81.8 per cent brain in the
interior. Nine subjects, three per clinical group, FSL FAST labels, the pipeline's own head and
interior rule, median over the middle half of each volume.

Three things hold together and none of them stands alone: the shell carries a weak but real
class signal, about a quarter of the shell is brain tissue, and this instrument cannot separate
the two contributions. That last clause is the claim.

Two supporting facts. The interior covers 0.456 to 0.473 of head area in these volumes against
0.501 on the JPEG side, so the volume measurement describes the same strip the probe used. And
the grey-white share does not order clinically, the highest being a young control and the
lowest a CDR 0 control, so the spread is anatomy rather than disease.

The informative part is the ring: inside the head but outside the eroded interior, it carries
+0.0227 [+0.004, +0.046] over the frame background, which is below chance at
-0.0038 [-0.008, -0.001]. So the signal is in the head shell, which is the one part whose
brain-tissue status is unresolved.

## Caveats, stated rather than implied

Nine subjects, axial slices only, and FAST is derived from the session-average volume, so it is
not independent of the release's preprocessing. The segmentation is an instrument for
interpreting the probe and never an input to it. And the word border on this page never means
non-brain: the region is a shell of scalp, skull, muscle and cortical rim together, and calling
it brain-free would be a claim this instrument cannot support.

## Evidence

| what | where |
| --- | --- |
| the six regions on the balanced-accuracy frame | `claims/claim_table.csv` N45 to N50 |
| the donor swap, both models | `claims/claim_table.csv` N51 |
| the blackout in both models | `claims/claim_table.csv` N52 |
| the shell composition | `claims/claim_table.csv` N53 |
| the transform check | `claims/claim_table.csv` N54 |
