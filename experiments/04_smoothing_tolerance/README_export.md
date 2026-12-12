# Export: Route A panel (162 people, 81 pairs) and the magnitude probe

Provenance note first. The two files named in the request,
`2_crossover_per_subject-c9fb4d51.csv` and `1_main_panel_per_subject-4a1f8ae8.csv`,
are not mine. I never created files with those names or hash suffixes, and I did
not rename mine to match, because a reader who then treats my panel as that
panel would be comparing two different cohorts. What is here is the same content
under my own names:

- `manifest_routeA_162.csv` - the 162 subject ids, class, label, pair id, and
  which acquisition is A, B and held out.
- `per_subject_routeA.csv` - the same 162 people with the four cell scores, the
  three movement values, the four flip indicators, and the two distances that
  enter the magnitude probe.
- `per_subject_routeA.csv` contains both the crossover cells and the main-panel
  values in one file; there is no separate main-panel file because they are the
  same 162 people in the same run.

## Data
Kaggle `ninadaithal/imagesoasis`, 86,437 JPEG slices, 1,417 acquisitions,
347 subjects. Layout `Data/<class folder>/OAS1_NNNN_MRn_mpr-k_SSS.jpg`, 61 slices
per acquisition (slice indices 100 to 160). Class comes from the folder name:
Non Demented 266 subjects, Very mild Dementia 58, Mild Dementia 21, Moderate
Dementia 2. There is no metadata table in this export: no age, no sex, no visit
date, no scanner. CDR is whatever the folder says.

## Extraction (`extract.py`, deterministic, no randomness)
Per acquisition, all 61 slices decoded at half resolution (248 x 124), then:

- `full`: whole frame, no mask, intensity / 255.
- `interior`: head mask = threshold at max(25, 10 percent of slice max), largest
  connected component, hole fill, 3x3 closing. Interior = distance-transform
  erosion of the head mask at 0.35 of its maximum distance, largest component,
  fill and close. One acquisition-level crop (union of the per-slice interior
  masks) applied to every slice, zero outside the mask, intensity / 255.
- `aligned`: same interior mask, per-slice intensity z-score inside the mask,
  per-slice square window of side 2.6 x sqrt(mask area / pi) centred on the mask
  centre of mass, rescaled to 0..255 for storage.

Each slice resized bilinearly to 24 x 24, the 61 slices interpolated linearly to
24 planes, stored as a 24^3 float16 volume. Analysis downsamples 24^3 to 12^3 by
2 x 2 x 2 block mean, giving 1,728 features, flattened.

## Panel filter (exactly)
1. A subject is eligible if its MR1 session has `mpr-1` and `mpr-2` and at least
   three distinct `mpr` values, so a third acquisition exists that is never
   trained on. Held-out acquisition = the last `mpr` in sorted order (mpr-3 or
   mpr-4). 345 subjects are eligible.
2. Positive class = folder in {Very mild Dementia, Mild Dementia, Moderate
   Dementia}: 81 subjects. Negative = Non Demented: 264.
3. Pairing: greedy 1-D nearest matching on `interior_volume_proxy`, the sum of the
   interior 24^3 volume of the subject's A acquisition. Positives are taken in
   ascending proxy order, each matched to the nearest unused negative. 81 pairs,
   162 people. The proxy is in `manifest_routeA_162.csv`.
4. Unrelated-swap control: not constructible at this contrast, because all 81
   dementia subjects are in the panel and no spare positive-class donor exists.

## Readout (`analyze.py`)
- Rows: two per person, acquisition A then acquisition B, so even row indices are
  A and odd are B. Order matters for the arm definitions.
- Standardisation: per-feature mean and standard deviation computed on the
  training rows of the fit in question, sd floored at 1e-6. No other
  normalisation, no PCA.
- Logistic: `sklearn.linear_model.LogisticRegression(C=1.0, max_iter=3000)`,
  defaults otherwise (lbfgs, no class weight). Deterministic, no seed.
- Arms: `00` recorded labels; `10` A flipped; `01` B flipped; `11` both flipped.
- Movement toward the wrong label for person i: `(s_arm - s_00) * (+1 if y=0 else
  -1)`, where `s` is P(class 1) and class 1 is the positive class.
- Unseen-person AUROC: `GroupKFold(n_splits=5)` over the 345 eligible subjects,
  groups = subject id, two rows per subject (mpr-1, mpr-2), no shuffle, folds
  identical across every representation, sigma and arm. Standardisation fitted on
  the training folds only. Panel AUROC restricts the pooled predictions to the 162
  panel people (324 rows).
- MLP (not used in the magnitude result): `MLPClassifier(hidden_layer_sizes=(256,),
  max_iter=200, alpha=1e-4)`, `random_state` 0, 1, 2 averaged.

## Magnitude probe (`magnitude.py`)
- `s_i = ||z(E) - z(A)|| - ||z(E) - z(B)||` in the same standardised space as the
  arm-00 fit, so positive means A is the farther and B the more similar training
  acquisition.
- `m_i` = movement toward the wrong label in arm 10, where only A is flipped.
- Prediction under test: the model weights evidence by similarity, so flipping
  the farther acquisition moves the score less, and `m_i` falls as `s_i` rises.
- Bootstrap: `numpy.random.default_rng(0)`, 2,000 draws of 162 indices with
  replacement, `np.corrcoef` for r and `np.polyfit(..., 1)` for the slope.
- Result, brain-interior: r = -0.443, 95% CI [-0.521, -0.356], slope -0.0224
  [-0.0314, -0.0181]. Full frame: r = -0.343 [-0.465, -0.210], slope -0.0318
  [-0.0491, -0.0197].

## What reproduces what
`per_subject_routeA.csv` reproduces the 81-pair crossover cells and the magnitude
correlation with no refitting: mean movement 10 / 01 / 11 is 0.4329 / 0.5166 /
0.9496, and r(move10, s_i) = -0.4428. If a rebuild from native raw data disagrees
with those four numbers, the disagreement is in the extraction or the panel filter,
not in the readout.
