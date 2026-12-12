# Route A magnitude association: two tests

Run of 2026-12-12. Panel: the 162 people (81 pairs) of Route A, from
`inputs/manifest_routeA_162.csv`. Readout: logistic regression, C = 1.0, max_iter 3000,
on 1,728 features (24^3 block-mean downsampled to 12^3), per-feature standardisation
from the training rows with sd floored at 1e-6. Rows: two per person, A then B, so even
indices are A. Seed 0; 2,000 bootstrap draws over people; 200 label permutations.
Per person: `s_i = d(E,A) - d(E,B)` in the arm-00 standardised space, and `m_i` the
movement toward the wrong label in arm 10 (only A flipped).

Everything below is reproducible with `code/regenerate.sh`, which downloads the 12
release discs, verifies their sha256 against `inputs/disc_sha256.txt`, rebuilds the
features from native voxels, reruns every probe and compares the four output files
against `out/checksums.sha256`.

## What was reproduced first

The analysis code run on the producer's own 12^3 features returns the published numbers
exactly, with no refitting of anything:

| representation | r | 95% CI | slope | B more similar | mean movement |
|---|---|---|---|---|---|
| brain interior | -0.4428 | [-0.5212, -0.3564] | -0.02243 | 56.2% | +0.4329 |
| full frame | -0.3428 | [-0.4645, -0.2098] | -0.03176 | 66.0% | +0.4109 |

## Test 1. Is the association mechanically forced by the shared held-out scan?

Verdict: no.

How the two quantities share the scan: `s_i` measures both distances from the held-out
scan E, and `m_i` is the change in the model's score at E when A's label flips. E is the
probe in the first and the prediction target in the second, so any property of E that
moves it in feature space enters both. Four constructions separate that from a genuine
similarity weighting. All four use the export's own features.

1. `s_i` rebuilt from the spare acquisition (mpr-3), which is never a training row, so
   it shares no scan with `m_i`. n = 147 (the `spare_ok` flag, not a count: the 15
   three-repeat people are excluded because there mpr-3 IS the held-out scan; the
   six-repeat subject OAS1_0351 is included and has mpr-3 spare).
   - brain interior: r = -0.346, 95% CI [-0.473, -0.208], slope -0.0132
   - full frame: r = -0.153, 95% CI [-0.360, +0.038]
2. The full-frame drop is explained by the reliability of the similarity contrast, not by
   the construction failing: r(s at mpr-3, s at E) is 0.627 for interior and 0.106 for
   full frame. Attenuation predicts -0.443 x 0.79 = -0.35 interior (observed -0.346) and
   -0.343 x 0.33 = -0.11 full frame (observed -0.153).
3. The whole probe re-run with the spare acquisition as the held-out scan, so neither
   quantity touches the original held-out scan at all:
   - brain interior: r = -0.458, 95% CI [-0.542, -0.379], slope -0.0215
   - full frame: r = -0.342, 95% CI [-0.466, -0.192], slope -0.0264
4. Two controls. Permuting `s_C` across people gives a null of [-0.158, +0.159]
   interior. Permuting the training labels, which leaves the geometry untouched and
   destroys only the labels, centres the null on zero: mean +0.013, 95% [-0.167, +0.176]
   interior and +0.007, [-0.138, +0.148] full frame, with 0 of 200 draws as negative as
   the observed value, p = 0.005 (the floor of 200 permutations). And `m_i` is not a
   function of the two distances: regressing it on d(E,A) and d(E,B) explains 19.9
   percent of its variance interior, 13.7 percent full frame.

Qualification, stated plainly: in the full-frame representation the cross-acquisition
similarity contrast is close to noise (reliability 0.106), so that arm's disjoint
construction (1) is inconclusive rather than supportive. Its within-scan re-run (3) is
not.

## Test 2. Does it survive replacing the Kaggle JPEG export with OASIS-1 native RAW?

Verdict: yes, in both representations. The interior arm is unchanged within noise; the
full-frame arm attenuates by 0.08 to 0.11 and stays clear of zero. But the full-frame
arm is not on a common intensity scale across acquisitions, so the interior arm is the
one to trust.

The rebuild is the same features from voxels, not a different feature set. Geometry,
measured against the export's own JPEGs: slice i of an acquisition is plane i along
axis 1 (A-P) of the release's 256x256x128 int16 MPRAGE volume, transposed to (128, 256);
the export carries planes 100 to 160. JPEG slice 130 of OAS1_0031 is plane 130.

| arm | representation | r | 95% CI | slope | B more similar | mean movement |
|---|---|---|---|---|---|---|
| export (reference) | brain interior | -0.4428 | [-0.5212, -0.3564] | -0.02243 | 56.2% | +0.4329 |
| RAW, per-acquisition scaling | brain interior | -0.3309 | [-0.4341, -0.2449] | -0.01180 | 56.2% | +0.4399 |
| RAW, native 12-bit scale | brain interior | -0.3588 | [-0.4690, -0.2701] | -0.01298 | 54.9% | +0.4357 |
| export (reference) | full frame | -0.3428 | [-0.4645, -0.2098] | -0.03176 | 66.0% | +0.4109 |
| RAW, per-acquisition scaling | full frame | -0.2617 | [-0.3870, -0.1162] | -0.02158 | 67.3% | +0.3984 |
| RAW, native 12-bit scale | full frame | -0.2289 | [-0.3599, -0.0880] | -0.01872 | 65.4% | +0.3984 |

Change in r against the export, paired bootstrap over people (resampling the stored
per-person values, no refitting):

| representation | arm | delta r | 95% CI | corr(s_export, s_raw) | corr(m_export, m_raw) |
|---|---|---|---|---|---|
| brain interior | per-acquisition | +0.112 | [-0.008, +0.218] | 0.335 | 0.236 |
| brain interior | native | +0.084 | [-0.048, +0.198] | 0.188 | 0.172 |
| full frame | per-acquisition | +0.081 | [+0.002, +0.170] | 0.928 | 0.851 |
| full frame | native | +0.115 | [+0.042, +0.197] | 0.942 | 0.860 |

How much the input actually changed, person by person: the rebuild's 12^3 features
correlate with the export's at 0.997 (full frame, minimum 0.973) and 0.977 (interior,
mean, minimum 0.662). The interior representation is the more pipeline-sensitive one
because its mask and acquisition-level crop depend on a slice maximum, and a few pixels
of crop difference move the 24x24 sampling. That is why its per-person `s_i` correlates
only 0.34 with the export's even though the features themselves agree at 0.98: `s_i` is
a difference of two distances, so small feature perturbations flip its sign for some
people.

One more result that constrains how Test 1 should be read on the rebuild: in the RAW
arms the cross-acquisition version of the disjoint probe does not reproduce
(r = -0.004 interior, -0.123 full frame, both intervals spanning zero), while the
within-scan re-run does (r = -0.334 interior, -0.388 full frame, both clear of zero).
The reliability of the similarity contrast across acquisitions falls from 0.627 in the
export's interior features to 0.279 in the rebuild. The association is therefore
robustly a within-scan relation and less robustly a person-level one.

### Is the full-frame arm comparable at all?

No, not in absolute intensity, and this was measured rather than assumed.

- For volumes that span the full 12-bit range, the export is one global affine map of the
  release's voxels: JPEG = 0.0606 x voxel + 2.07 pooled over 61 slices, R^2 0.961,
  per-slice slopes 0.0609 +/- 0.0031. A global affine cancels exactly under the
  per-feature standardisation, so for those volumes the arm would be comparable.
- It is not global. OAS1_0354's mpr-1 and mpr-2 span only about 5.9 percent of the 12-bit
  range in the release (raw maximum roughly 240 of 4095). Under one global map their
  exported slices would peak near 16 grey levels. Their exported features are
  indistinguishable from the rest of the panel (24^3 mean 0.165 against a panel 5th to
  95th range of 0.138 to 0.176). Across the panel the export's per-person intensity
  level is much flatter than the release's, coefficient of variation 8.2 percent against
  14.2 percent, while still correlated with it at r = 0.55.
- So the export scales intensity per acquisition, and the full-frame representation
  carries an acquisition-level brightness and contrast factor that does not cancel under
  per-feature standardisation, which is per feature across subjects. The RAW arm
  therefore runs two intensity arms: `native` (the release's own values, 12-bit scaled by
  1/16) and `per-acquisition` (each volume normalised by its own maximum to 0..255,
  which is the closest implementable stand-in for the export's rule). The brain-interior
  representation keeps the same scaling, so the two representations remain comparable to
  each other, but neither is on a common intensity scale across acquisitions.
- The concern that this brightness signature is part of what the full-frame arm
  memorises does not hold up in the export's own features: the movement `m_i` is
  essentially unrelated to the A-minus-B brightness difference (r = +0.077 interior,
  +0.066 full frame) and adding that difference to a regression on the two distances
  changes R^2 by less than 0.01.

## Files

- `out/results_raw.json` - every statistic for the four RAW arms (r, CI, slope,
  probe-C constructions, permutation nulls, pipeline agreement)
- `out/export_probe.json` - the same for the export's features, i.e. Test 1
- `out/per_person_both.csv` - per person, per representation, per arm: d(E,A), d(E,B),
  s_i, m_i, the two arm scores, and the feature correlation against the export
- `out/per_person_raw.csv` - the rebuild's per-person table
- `out/checksums.sha256` - sha256 of every file in this folder
- `MANIFEST.json` - environment, seeds, commands, and the hash and size of every file
- `code/` - the pipeline: `extract_raw.py` (features), `driver.py` (per-disc driver),
  `probe_core.py` (the statistic), `run_export.py`, `run_raw.py`,
  `dump_per_person.py`, the measurement probes, and `regenerate.sh`


## Added after the first report: cross-person prediction

Asked for afterwards, so it sits outside the two verdicts above and does not change them.
Pre-registration and thresholds are in `PRE_REGISTRATION_predictive.md`, written before the
run. Split by pair; nothing from the held-out half enters the fit, including the
standardisation. Result: the relation does not predict held-out people.

| arm | direction 1 R2 (95% CI) | direction 2 R2 (95% CI) | median over 20 splits |
|---|---|---|---|
| export full frame | -0.170 [-0.320, -0.064] | +0.046 [-0.057, +0.156] | -0.079 |
| RAW native full frame | -0.166 [-0.291, -0.078] | +0.028 [-0.046, +0.095] | -0.058 |
| RAW per-acquisition full frame | -0.219 [-0.370, -0.111] | +0.030 [-0.060, +0.112] | -0.056 |
| brain interior, all three | not evaluable: the fit saturates at 80 training people, the training-half movement becomes nearly constant and the slope blows up | | |

The reason is in the target, not the predictor: `m_i` is fit-dependent. Mean movement among
the people a model was fitted on is 0.40 to 0.45; among the people that same model never
saw it is 0.05 to 0.25. The within-half correlation between `s` and `m` is +0.19 in one
direction and -0.12 in the other for the export's full frame, so the association does not
reappear in a held-out half either. Numbers: `out/predictive_oos.json`.

## Two things this run did not settle

- The export's exact per-acquisition intensity rule. It is per acquisition; whether it is
  maximum-to-255, a percentile window or a window-and-level is not pinned, because the
  one subject whose acquisitions differ enough to distinguish them (OAS1_0354) was
  processed and its disc dropped before its volumes were kept. `code/probe_rule_0354.py`
  is written and runs on that subject's volumes; it needs `keep0354/OAS1_0354_MR1/RAW`.
- The export's provenance. The slices match the release's RAW volumes plane for plane, but
  the per-acquisition intensity scaling is not something the release contains, so the
  export passed through a conversion step whose code is not available here.
