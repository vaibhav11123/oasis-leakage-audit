# border_refit_20261215: the border-donor probe, refitted and recoverable

**Status:** fitted, bundled, and replayed from a clean directory. Evidence level: **replay verified**.

## Why this run exists

The 13 December border delivery is 28 aggregate rows. It shipped no spec and no code, its own config
records `"spec_status": "reconstructed-after-run"`, and its `run.py` states that it cannot re-derive the
delivery from the 86,437 JPEGs "because the run's code was not delivered". A search of this machine for
`*.joblib`, `*.pkl`, `*.skops`, coefficient, intercept and scaler artefacts found nothing outside library
stubs; `~/.kaggle` does not exist. The original fits and the scoring path are therefore unavailable, and
the December table stays in the record as **aggregate checked, original fit unavailable**.

This run replaces it with a result that is defensible end to end.

## Protocol

Written to `outputs/protocol.json` before any score was read.

- **Panel:** the 347 patients and five patient-disjoint folds of `exposure_curve_20261215`, seed 20260615.
- **Positive class:** CDR 0.5 or worse (class index >= 1).
- **Features:** 16x16 grayscale / 255.
- **Model:** logistic regression, C=1.0, lbfgs, max_iter 1000, fitted **inside each training fold**,
  unweighted and with `class_weight="balanced"`.
- **Preprocessing:** `StandardScaler` inside the same pipeline, so it is fitted per fold and saved with
  the coefficients.
- **Ring width:** 2 pixels of the 16-pixel frame, fixed before scoring.
- **Arms:** `original`, `self_paste`, `same_class_donor`, `opposite_class_donor`. Every arm, the sham
  included, goes through `research/border_auroc_20261213/arms.py::apply_edit`.
- **Donors:** a training-fold patient of the same class (or of a different class for the opposite arm) at
  the same stored position, drawn with a seed built from SHA-256 so a replay draws the same donors.
- **Readout:** patient-level mean positive-class probability, AUROC against CDR 0.5 or worse.

## Result

| weighting | arm | AUROC | change vs original (95% interval) |
| --- | --- | --- | --- |
| unweighted | original | 0.7876 | - |
| unweighted | self-paste sham | 0.7876 | 0.0000 (0.0000, 0.0000) |
| unweighted | same-class donor border | 0.8807 | +0.0931 (0.0386, 0.1494) |
| unweighted | opposite-class donor border | 0.5819 | -0.2057 (-0.2771, -0.1360) |
| class-weighted | original | 0.7895 | - |
| class-weighted | self-paste sham | 0.7895 | 0.0000 (0.0000, 0.0000) |
| class-weighted | same-class donor border | 0.8628 | +0.0732 (0.0163, 0.1347) |
| class-weighted | opposite-class donor border | 0.5686 | -0.2209 (-0.2882, -0.1480) |

The self-paste arm is a no-op by construction and comes back bit-identical, which is the check that the
edit path itself carries nothing. The border ring carries class information: pasting a same-class donor's
ring raises AUROC (0.8807 unweighted), pasting an opposite-class donor's ring drops it from 0.7876 to
0.5819 (written 0.788 → 0.582; claim rows RF01, RF03), in both weightings. Quote the AUROCs; do not
sloganize the opposite-class arm as “below chance.”

## Artifact and recovery

- **Bundle:** `~/oasis-audit-data/border_refit_20261215/bundle/` (ten frozen joblib pipelines, one per
  fold and weighting, each carrying the scaler, coefficients, intercepts, class order, training and
  evaluation patient lists and the ring width), plus `manifest.json` and the participant-linked
  `per_patient.json` beside it. Participant-linked files stay in the authorized data store and are never
  committed.
- **Manifest SHA-256:** recorded in `outputs/bundle_manifest.sha256` and in the commit message.
- **Recovery command,** from an empty directory, with the bundle retrieved from the recorded location:

      cp -r <bundle-dir>/* /tmp/replay && cd /tmp/replay
      python3 <repo>/research/border_refit_20261215/protocol.py arms /tmp/replay <repo>/research/border_refit_20261215/outputs

  It verifies every hash in the manifest, loads the frozen pipelines, checks the saved class order against
  the loaded one, regenerates all four arms from the export at the manifest's recorded SHA-256, and
  recomputes AUROC and the paired intervals. `outputs/replay_receipt.json` is the receipt: hashes verified,
  per-patient differences, AUROC, contrasts.

## Differences from the 13 December delivery, as far as they can be established

1. Panel: December used an 81-pair, 162-subject panel; this run uses the 347-patient exposure panel.
2. Arms: December's C rows name `own_model`, `same_label_border`, `opposite_label_border` and
   `blacked_out_border`. This run names `original`, `self_paste`, `same_class_donor`,
   `opposite_class_donor` and has no blackout arm.
3. Readout: December reports border, mask and widened-panel AUROCs at sigma 4 and 6 on blurred frames.
   This run edits an unblurred 16x16 frame at ring width 2 and reports one readout per arm.
4. Nothing in December's 28 rows pins a fold manifest, a donor rule or a seed, so no numerical comparison
   between the two is claimed. December's numbers are not replaced; they stay labelled aggregate checked.
