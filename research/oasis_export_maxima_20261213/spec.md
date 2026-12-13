# Probe: oasis_export_maxima_20261213

Written 2026-12-13. Status: reconstructed after the run, and `config.json`'s `spec_note` says
what that costs. The question, the population and the statistic were fixed by claim row D22
before this probe existed; the measurement that established the export is reachable was made
before this text was written, so the probe does not claim a pre-registration it did not perform.

## 1. Question

Does claim row D22 reproduce from the Kaggle export: on the 183 JPEG slices packed for the
audited subject, do the per-slice intensity maxima run 221 to 255, with 11 to 13 of the 61
slices of a volume pinned at 255?

## 2. Eligible population

The subject is `OAS1_0354`. D22 calls it "the audited subject": it is the one subject in the
export whose acquisitions differ enough in intensity span to tell a per-acquisition scaling rule
apart, which is why the magnitude package names it and why the row's measurement was made on it.

The input is `ninadaithal/imagesoasis` version 1, the 86,437-slice export, pinned in
`config.json` at 1,322,017,985 bytes and sha256
`441c77909d9d6c791bd9e7098786f0dcdac8a744498727763e1c3ecec5c9b3d0`. `run.py` refuses any other
file.

The export carries four series for this subject, `mpr-1` to `mpr-4`, 61 slices each, 244 JPEGs.
D22's denominator names 183, which is three volumes of 61. The primary population is therefore
`mpr-1`, `mpr-2` and `mpr-3`, the three acquisitions the magnitude package compares against the
release's native voxels. The row does not say which three, so all four volumes are also computed
as a sensitivity, and the probe reports whether the row's statistic depends on that choice.

Slices are taken as stored: every member of the zip whose basename starts with the subject id,
no resampling, no re-encoding, nothing dropped.

D22 does not name its subject, so the probe also asks whether the row's numbers are generic to the
export. The same readout is computed for a sample of other subjects under a rule fixed in
`run.py`: subjects holding at least three series, sorted by id, every seventh, the first forty,
excluding the audited subject, each read over its first three series. If most of that sample
produced 221 to 255 with 11 to 13 pinned slices, then "the audited subject" could be almost anyone
and the row's identification would be worth nothing.

## 3. Statistic

For each JPEG, the maximum 8-bit pixel value after decoding. The export writes the slices as
RGB with all three channels equal, so the maximum of the array and the maximum of the
`L` conversion are the same number; `run.py` counts the slices where the channels are identical
and that count is declared below, so the equivalence is checked rather than assumed.

Per volume: the number of its 61 slices whose maximum is exactly 255, which is what "pinned at
255" means here. Across the 183: the minimum and the maximum of the 183 per-slice maxima.

There is no interval and no draw. This is a census of every slice in the population, not a
sample from it, and D22 states a range rather than an estimate with uncertainty.

## 4. Decision rule

The row reproduces if, over the 183 JPEGs, the minimum per-slice maximum is 221, the maximum is
255, and each volume's count of slices pinned at 255 falls inside 11 to 13 inclusive.

A near miss is not rounded into a pass. If any of those numbers comes out otherwise, the probe
reports both values, the row's and the measured one, and says the row does not reproduce.

## 5. What would falsify it

A minimum other than 221 over the 183 slices, a maximum other than 255, or any volume whose
count of slices pinned at 255 is below 11 or above 13. For the identification, a sample in
which many subjects reproduce the row would weaken it: the row's numbers would then say
nothing about which subject was measured. Equally, a maximum of 255 on a slice
count outside the stated band in every volume, or a subject whose series are not 61 slices, would
show the denominator in the row to be wrong.

## 6. Declared values

| value | declared | file |
| --- | --- | --- |
| `primary.n_jpegs` | 183 | `outputs/slice_maxima.json` |
| `primary.maxima_min` | 221 | `outputs/slice_maxima.json` |
| `primary.maxima_max` | 255 | `outputs/slice_maxima.json` |
| `primary.count_at_255_min` | 11 | `outputs/slice_maxima.json` |
| `primary.count_at_255_max` | 13 | `outputs/slice_maxima.json` |
| `sensitivity_four_volumes.n_jpegs` | 244 | `outputs/slice_maxima.json` |
| `sensitivity_four_volumes.maxima_min` | 221 | `outputs/slice_maxima.json` |
| `sensitivity_four_volumes.maxima_max` | 255 | `outputs/slice_maxima.json` |
| `sensitivity_four_volumes.count_at_255_min` | 11 | `outputs/slice_maxima.json` |
| `sensitivity_four_volumes.count_at_255_max` | 13 | `outputs/slice_maxima.json` |
| `subject.series` | 4 | `outputs/slice_maxima.json` |
| `subject.slices_per_series` | 61 | `outputs/slice_maxima.json` |
| `slices_with_identical_rgb_channels` | 244 | `outputs/slice_maxima.json` |
| `n_subjects_scanned` | 40 | `outputs/neighbour_scan.json` |
| `n_exact_matches` | 0 | `outputs/neighbour_scan.json` |
| `maxima_min_min` | 223 | `outputs/neighbour_scan.json` |
| `maxima_min_max` | 248 | `outputs/neighbour_scan.json` |
| `count_at_255_min_min` | 5 | `outputs/neighbour_scan.json` |
| `count_at_255_max_max` | 49 | `outputs/neighbour_scan.json` |

## Notes

What the probe can claim. D22 reproduces on the primary population to every stated number: 221
to 255 over 183 JPEGs, with 13, 11 and 12 of 61 slices pinned at 255 in `mpr-1`, `mpr-2` and
`mpr-3`. Adding `mpr-4` does not move the row: its own minimum is 229 and it pins 11 slices, so
the range stays 221 to 255 and the count band stays 11 to 13 over 244 JPEGs. The row's numbers
are therefore not an artefact of which three of the four volumes were packed.

What is deliberately not written. The 244 per-slice maxima are computed in memory and dropped. `docs/data-availability.md` says no data is in this repository and `docs/image-analysis.md` says no per-slice rows leave the run archive, so the committed output carries per-volume aggregates only: slice count, index range, minimum, maximum and the count pinned at 255. Every number D22 states is one of those aggregates.

The identification. None of the 40 sampled subjects reproduces the row: their minima run 223
to 248 and their pinned counts 5 to 49, while the audited subject sits at 221 and 11 to 13.
The row's numbers are therefore not what the export produces generically, which is what
makes `OAS1_0354` the subject the row measured rather than an assumption.

What it cannot claim. It measures the export's JPEGs, not the OASIS-1 release's native voxels,
and the conversion that produced them has no available code: the probe says what the export did
to intensity, not why. It also cannot recover the original measurement's own packed set, because
that set was never kept; it recomputes the same quantity from the export the row names. And it
says nothing about the other 346 subjects: the population is one subject, by the row's own
denominator.
