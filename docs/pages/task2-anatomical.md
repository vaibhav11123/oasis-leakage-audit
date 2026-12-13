# Task 2: the stored index, and the anatomical level it cannot carry

The question this page answers is whether a stored slice index can be given an anatomical
meaning in this dataset. It cannot. What the data does support is a cohort average, and this
page states that too, but the average is not a claim about a slice in a person.

## The transform passed, so this is not a file-format failure

The export slice index is the native slice index at offset zero. At indices 100, 130 and 145,
across six subjects whose native OASIS-1 volumes were pulled from the WUSTL open directory,
the best match for an exported image is the native slice with the same index, at normalised
cross-correlation 0.987 to 0.992, and the neighbouring indices are clearly worse (P20).
Series tokens are not shuffled either: mpr-1 through mpr-4 each match the native series of
the same name at 0.988 to 0.989 (P21).

So the file-format question is settled in our favour. An index in this export names a plane
in a real volume, and it names the plane the native file calls that index. What follows is an
anatomy result, not a data-handling failure.

## Landmark placement is precise

The annotations themselves are good. Across 85 rater-against-expert pairs in matched frames,
the median disagreement is 0.73 mm and the 90th percentile 1.87 mm (P22).

| structure | median disagreement (mm) |
| --- | --- |
| anterior and posterior commissures | 0.32 |
| frontal horn | 0.72 to 0.76 |
| temporal horn | 0.7 to 1.2 |
| indusium griseum | 1.4 to 1.6 |

The commissures are the tightest and the indusium griseum the worst, and every structure is
under 2 mm (P23).

One caveat belongs here rather than later. 23 of the 138 released annotation files, 17 per
cent, are not in their subject's ground-truth frame. They are the same anatomy under a rigid
transform, and they align to 1.1 to 1.9 mm once that transform is applied, so taken at face
value a fifth of the files would misplace every landmark by centimetres (P24).

## The transform that is missing

What the release does not carry is the transform from the annotation frame to the volumes it
distributes. The fcsv coordinates cannot be placed in the OASIS ANALYZE grid: tested against
it, they fall outside it on two axes (P25). The release was made on scanner geometry that the
distribution does not carry. The OpenNeuro mirror is deleted as a duplicate, the git-annex
objects were never published to any remote, and the ANALYZE headers carry no scanner origin.

Mapping a landmark to a slice index therefore needs a registration the release does not
provide, and the accuracy of that mapping would be the registration's rather than the
annotations'. The precision measured above is a different quantity: how well two people agree
on where a plane is, not where that plane sits in a volume.

## The two spreads that decide it

Anatomy is tight. Relative to the anterior commissure, across the 27 annotated subjects in
the export:

| quantity | value |
| --- | --- |
| frontal horn, above the anterior commissure | 25.6 mm, SD 3.2 |
| the same on the left | 26.1 mm, SD 2.8 |
| temporal horn | SD 2.4 to 3.2 |

AC-PC distance is 26.4 plus or minus 1.4 mm over the same subjects (P26, P27), which is also
the sanity check that these coordinates are millimetres.

Storage is not tight. The head's position within the stored slice axis varies with SD 14.4
indices across the 327 subjects with a complete 61-slice mpr-1 series, with a full range of 66
indices; 58 per cent sit 9 or more indices from the cohort mean placement and 26 per cent 18
or more (P28). The measure is not a proxy for something else: it agrees with the head's centre
index read directly from the native volume at r 0.917 on the 38 subjects where both exist
(P29).

Millimetres against indices is the finding, and it is why the anatomy cannot be carried by
the index.

## The arithmetic that decides it

An 18-index band is 1.25 standard deviations of that placement spread (P31). The same stored
index therefore does not select the same anatomical level in two people, by more than the band
the Task 2 reading depends on, before anatomy is considered at all. Adding the anatomical term
in quadrature moves the SD to 14.7.

The repository's own bands are 7 to 8 positions wide (P30, `results/slice_position_bands.csv`).
Against an 8-index band the placement SD is 1.8 bands rather than 1.25, so the conclusion
strengthens on the tree's own definition instead of resting on the 18.

## The verdict

No per-slice anatomical claim is available, not even in the controls, so the ventricular
reading of the stored-index peak at index 132 is retired and the peak stays a stored-index
result.

It does not say the transform failed, because the transform passed. It does not say the peak
is not at the ventricular level on average: the cohort mean placement is well determined, with
a standard error of 0.8 indices, and index 132 sits about 3.5 indices above the mean head
centre, which is where the ventricles are (P32). What fails is applying the average to a
person. The controls do not recover the claim for the same reason the cases do not have it:
the release provides no annotation-to-volume registration for any subject, so no subset of
subjects, controls included, can be given a per-slice anatomical label.

## Four objections, answered

**The sample is not representative.** It is, on the number that matters. 22 of the 27
annotated subjects have a complete series, and their shift SD is 14.5 against 14.3 for the
other 305; their mean placement sits 5 indices lower, which does not touch the spread (P33).

**The spread is a scaling artefact.** The placement shift is uncorrelated with head size at
r 0.03 against the head's superior-inferior extent, on 38 subjects (P34).

**The axis direction might be assumed.** It is verified: native axial slices at index 60 show
the skull base and orbits, and at index 230 the vertex (P35).

**The quoted 30 to 35 indices.** P19's figure is about two standard deviations of a 14.4-index
placement spread (P36). That explains it, and it is why it keeps its quoted provenance instead
of standing as a third unexplained number.

## What is open

Which MPRAGE series the annotations were placed on. `participants.tsv` gives the session and
not the series, and the export carries four, so the annotation-to-slice chain has one
unidentified link. It does not change the spread.

20 of the 347 subjects lack a complete 61-slice series and are out of the placement
measurement, and none of them is among the 27 (P37).

## The record

27 of the 30 AFIDs-OASIS30 subjects are in the export, and one of those 27 is labelled Very
mild Dementia in the export although the release describes all 30 as MMSE 30 controls, so the
only class contrast inside the annotated set is a single subject (P38). That is why the class
comparison was never the point of this page, and it does not matter for the negative: the
mapping is unavailable for every subject regardless.

## Evidence

| what | where |
| --- | --- |
| the export index against the native slice index | `claims/claim_table.csv` P20, P21 |
| landmark precision, and the files outside their frame | `claims/claim_table.csv` P22 to P24 |
| the absent annotation-to-volume transform | `claims/claim_table.csv` P25 |
| the anatomical spread | `claims/claim_table.csv` P26, P27 |
| the placement spread and its validation | `claims/claim_table.csv` P28, P29 |
| the band widths this tree uses | `results/slice_position_bands.csv`, `claims/claim_table.csv` P30 |
| the arithmetic | `claims/claim_table.csv` P31 |
| the cohort mean placement | `claims/claim_table.csv` P32 |
| the four objections | `claims/claim_table.csv` P33 to P36 |
| the open items and the record | `claims/claim_table.csv` P37, P38 |
| the native-slice mapping already reported | `claims/claim_table.csv` P18, P19 |

Every number on this page is one of those rows. The anatomy rows, P20 to P29 and P31 to P38,
are carried in the claim table against the run that produced them, and that run's figure and
three tables now live in `research/anatomy_afids_20261213`, with a verifier that recomputes
every number this page quotes from them. Seven of the rows, P23, P26, P28, P31, P33, P36 and
P38, name the file that carries their number. Eleven do not, and each says why in its own
row: five need the gated native volumes, and the rest need the per-pair rater disagreement,
the released annotation files, the three-dimensional AC-PC distance or the mean head centre.
P37 was the exception and is now corrected: the delivered placement file puts five of the 27
annotated subjects among the 20 without a complete series, which is why the placement
measurement covers 22 of the 27, and the row now says that instead of claiming none of the
20 is annotated. The band widths are the tree's own and regenerate from
`results/slice_position_bands.csv`.
