# Attribution: what the two profiles say, and why neither carries a position claim

This page is the detail behind one sentence of the submission: the attribution is exploratory and
uses a reconstructed CNN, so no claim about where in the volume the model looks is made from it.
Everything here is reported rather than resolved, and the numbers are claim rows N61 to N69.

## The two profiles disagree

Gradient attribution from a CNN trained here is flat across slice position: the band shares run
0.119 to 0.128 and the same in both splits. Occlusion peaks in the middle of the sampled range,
with band shares from 0.030 to 0.204, and the two methods correlate at -0.390 on the slice-random
split and -0.629 on the patient-grouped one. A method that says the model reads the middle and a
method that says it reads everywhere cannot both be describing the same behaviour, and this page
does not decide between them.

## The sampled axis is not the stored axis

Taking every fourth slice reduced the CNN workload while preserving a regular grid across the
stored range: 16 positions per series and 22,672 slices of the 86,437. Five sampled positions are
therefore a third of the sampled axis and about an eighth of a series, which is the resolution any
removal test on this panel inherits.

The occlusion peak also moves between splits, 132 to 136 on the slice-random split against 140 to
144 on the patient-grouped one, so a single position claim is not supported by this panel even
before the two methods are compared.

## The slice-removal test

Removing five of the sixteen sampled positions, with the windows frozen before the script scored
them but not before the peak was seen, so the test is exploratory. It is scored on the retained
reconstruction, `research/cnn_arm_rerun_20261214`, and not on the fit the attribution numbers above
come from. That 2026-12-13 probe is not reproducible from retained artefacts: its aggregate JSON
survives and its checkpoints and per-slice probabilities do not, so its removal numbers cannot be
re-derived and the two rows now carry the retained fit's values:

| condition | true-class score | balanced accuracy |
| --- | --- | --- |
| none removed | 0.6281 | 0.3312 |
| middle five removed (120, 124, 128, 132, 136) | 0.6245 | 0.3173 |
| lowest five removed (100, 104, 108, 112, 116) | 0.6392 | 0.3330 |
| highest five removed (144, 148, 152, 156, 160) | 0.6223 | 0.3167 |

The middle-versus-low difference in true-class score is -0.0216 to -0.0084 on the paired
difference (N68), so the middle costs more score than the lowest five. The highest five cost 0.6223
against the middle's 0.6245, so the middle is not uniquely important.

The balanced-accuracy difference is -0.0358 to +0.0015 (N69), which includes zero: correctness does
not move detectably, and the position effect sits on the score. That interval is the corrected one.
The interval withdrawn on 15 December was computed by resampling one within-class correctness
indicator per patient and averaging the resampled vector over all 347 patients, which weights each
class by its frequency and so is not the mean of four recalls the row reports. The regression
fixture in `research/n69_resample_20261215/selftest.py` pins the size of that error: eight majority
and two minority patients all predicted majority give accuracy 0.80 and balanced accuracy 0.50, and
the withdrawn statistic returns 0.80. The corrected interval resamples patients inside their own
class in both arms in each draw and recomputes macro recall per draw.
