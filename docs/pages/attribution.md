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

Removing five of the sixteen sampled positions, with the windows frozen before this script scored
them but not before the peak was seen, so the test is exploratory:

| condition | true-class score | balanced accuracy |
| --- | --- | --- |
| none removed | 0.5848 | 0.3272 |
| middle five removed (120, 124, 128, 132, 136) | 0.5811 | 0.3219 |
| lowest five removed (100, 104, 108, 112, 116) | 0.5996 | 0.3272 |

The middle-versus-low difference in true-class score is -0.0253 to -0.0111 on the paired
difference (N68). The interval was corrected on 15 December 2026: the row carried -0.0185, which is
the point estimate rather than a bound, and the saved JSON gives the lower bound as -0.02534.

The balanced-accuracy difference, -0.0288 to +0.0173 as it was first written, is withdrawn from
this page and from the narrative until macro recall is recomputed within each paired patient
resample. The published interval resampled ordinary correctness indicators, which is the right
resampling for accuracy and the wrong one for a mean of four per-class recalls: a draw that happens
to contain no moderate patient has an undefined recall there and was scored as if the class were
absent. Until that is recomputed, the only statement this page makes about correctness is that the
position effect is on the score rather than on person-level correctness on this arm, whose balanced
accuracy is 0.3272 and whose classes are extremely imbalanced.
