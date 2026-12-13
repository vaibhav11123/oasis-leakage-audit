# oasis_export_maxima_20261213

Backs claim row D22. Recomputed from the export the row names, not from a delivery: the row was
`unverified` precisely because the 183 JPEGs it was measured on were never kept, and the way to
close it is to measure the same quantity again on the same public archive.

## What it found

The row reproduces to every number it states. On `OAS1_0354`, the subject D22 calls the audited
subject, the per-slice intensity maxima over the three packed volumes run 221 to 255, and 13, 11
and 12 of the 61 slices of `mpr-1`, `mpr-2` and `mpr-3` are pinned at 255, which is the row's
"11 to 13 of 61". Nothing in the estimate moves. Only the provenance does: `unverified` becomes
`path:research/oasis_export_maxima_20261213/outputs/slice_maxima.json`, and the proposal is in
`patches/claim_rows.json` rather than in `claims/claim_table.csv`, so that the row and the
generated pages and the census move together in one reviewed commit.

The export carries a fourth series for this subject, `mpr-4`. D22's denominator names 183
JPEGs, which is three volumes of 61, and does not say which three, so the probe computes all
four as well. The fourth volume's own minimum is 229 and it pins 11 slices, so the row's range
and band are unchanged over 244 JPEGs. The row's numbers are not an artefact of the choice.

## Why it is this subject

D22 says "the audited subject" and does not name it. The probe therefore computes the same
readout for a fixed sample of other subjects (at least three series, sorted, every seventh, the
first forty, each over its first three series). None of the 40 reproduces the row: their minima
run 223 to 248 and their counts pinned at 255 run 5 to 49, against the row's 221 and 11 to 13.
The numbers are not generic to the export, which is what supports reading `OAS1_0354`, the
subject the magnitude package singles out for its intensity span, as the one D22 measured.

## Where the input is

The export is `ninadaithal/imagesoasis` version 1, 1,322,017,985 bytes, sha256
`441c77909d9d6c791bd9e7098786f0dcdac8a744498727763e1c3ecec5c9b3d0`, fetched on 2026-12-13 from
`https://www.kaggle.com/api/v1/datasets/download/ninadaithal/imagesoasis` with no account, no
session cookie and no credential of any kind. It is not in the tree: it is 1.3 GB and carries
patient images under the OASIS-1 agreement. `run.py` takes the path from `--zip`, then
`OASIS_ZIP`, then `$OASIS_AUDIT_DATA_ROOT/kaggle/imagesoasis.zip`, and refuses any file whose
size or sha256 is not the pinned one.

    OASIS_ZIP=/path/to/imagesoasis.zip python3 research/oasis_export_maxima_20261213/run.py

The run reads 244 members of the archive, decodes each slice from its own bytes, and writes
`outputs/slice_maxima.json` and `outputs/neighbour_scan.json`. It takes about six seconds
and needs numpy and pillow. The per-slice
maxima are computed and then dropped: the output carries per-volume aggregates only, because
this repository ships no per-slice rows and no image data. Every number D22 states is an
aggregate.

## What it cannot claim

- It measures the export's JPEGs, not the OASIS-1 release's native voxels. The conversion that
  turned the release into these JPEGs has no available code, so this says what the export did to
  intensity and not why it did it.
- It is not the original measurement. The packed set behind D22 was never kept, so this is the
  same quantity recomputed from the archive the row names, not a recovery of the first run's
  bytes. It cannot say the two agree slice for slice; it can say the quantity reproduces.
- It says nothing about the other 346 subjects. The population is one subject, by the row's own
  denominator, and 221 to 255 on `OAS1_0354` is not a claim about the export's intensity range in
  general.
- The row's interpretation, that this rules out both a single global intensity map and a
  per-slice max-to-255 rule, is the row's own reading of these maxima and is not tested here.
  What is tested is the maxima themselves and the count pinned at 255.
