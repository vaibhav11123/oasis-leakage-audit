# ON-Harmony scanner-robustness identity run, 2026-12-12

Question: does a same-person structural-MRI match travel with the person across
scanners, or does it depend on the machine? Candidates held fixed; only the scanner changes.

Dataset: OpenNeuro ds004712 (ON-Harmony), CC0, DOI 10.18112/openneuro.ds004712.v2.0.1,
Warrington et al. 2025 Scientific Data. Downloaded 2026-12-12 from
https://s3.amazonaws.com/openneuro.org/ds004712/ (165 T1w, 1.5 GB, hashes in inputs_sha256.txt).

## Verified contents (from the files, not from the brief)
- 20 participants: 10 phase A, 10 phase B (participants.tsv).
- 165 T1w sessions, 8 scanner codes at 5 sites, 3 vendors:
  NOT1ACH Philips Achieva | NOT2ING Philips Ingenia | NOT3GEM GE DISCOVERY MR750 |
  NOT4GEP GE SIGNA Premier | OXF1PRI Siemens Prisma | OXF2PRI Siemens Prisma |
  OXF3TRI Siemens TrioTim | OXF4GEP GE SIGNA Premier
  (Manufacturer/Model per session in manifest_sessions.csv, from the T1w sidecars.)
- Subject x scanner matrix (counts = acquisitions):
  20 people on NOT1ACH, NOT2ING, OXF1PRI, OXF2PRI; 10 on NOT3GEM and OXF3TRI (phase A);
  10 on NOT4GEP and OXF4GEP (phase B).
- Within-scanner repeats: 9 people with 6 acquisitions on one scanner each
  (13192 OXF1PRI, 14229 OXF2PRI, 14230 OXF3TRI, 14482 NOT1ACH, 15320 NOT2ING,
  16745 NOT4GEP, 16766 OXF2PRI, 16974 OXF1PRI, 16975 OXF4GEP).
  Genuinely separate acquisitions, not derived: separate sessions, distinct sha256 per file,
  and scan_delays.csv records 21-449 days between the first and the repeats.

## Pipeline (frozen protocol, and what could not carry)
Features: defaced whole-head T1w -> rigid 6-param registration to a study-specific mean
template (built from the 20 OXF1PRI first sessions, unsupervised) -> resample to a fixed
4 mm grid (48x48x42, 192x192x168 mm, head centroid, RAS) -> clip at the 99.5th percentile.
Readout features: the frozen pca_feats (z-score on gallery rows, PCA 120 fit on gallery rows,
z-score PCs). With 20 gallery images the PCA rank is 19, so n_components = 19 in the n=20 arm
(per pair in tables/table_cross_scanner_pairs.csv).
Readouts: 1-NN closed-set identification (primary), 5-NN majority, nearest centroid
(identical to 1-NN with one image per class), plus multinomial logistic and a 256-unit MLP
trained leave-one-scanner-out on the other five scanners (5 images per person).
One result per person; person-level rates with Clopper-Pearson and bootstrap intervals.
Controls: shuffled query labels (25 seeds per ordered pair) and a fixed derangement.

Not carried across: the frozen protocol's brain-extracted, atlas-registered space (OASIS
masked_gfc, 44x52x44). No FSL/ANTs here, so no skull stripping and no atlas registration;
the whole-head arm is what runs. Identity here can include skull, scalp and neck, not only
brain. A study-template rigid registration replaces atlas registration (mean NCC 0.433,
min 0.181, max |rotation| 74.6 deg: some volumes are poorly registered, which biases the
recovery rates down, not up).

## Results (tables/table_main.csv, results.json, predictions*.csv)
| quantity | value | 95% | n people | chance |
|---|---|---|---|---|
| cross-scanner 1-NN, 4 shared scanners | 0.529 | 0.429-0.629 (bootstrap) | 20 | 0.050 |

The unrounded estimate and its bounds behind that row are committed, in the 2026-12-12 rerun
that reproduced this table to the digit: `experiments/17_onharmony_cross_scanner/results.json`
holds `X4.mean_rate` = 0.5291666666666667, and
`experiments/17_onharmony_cross_scanner/analysis.log` line 6 prints the same estimate with
`CI(0.4291666666666667, 0.6291666666666667)` and the mean rank of the true match, 3.46 of 20.
The numbers in this table are that run's, so the table cites a file rather than restating a
rounded figure; the pair readout in that directory is newer than this arm and is not what these
cells come from.
| cross-scanner 1-NN, phase A (6 scanners) | 0.477 | 0.397-0.553 | 10 | 0.100 |
| cross-scanner 1-NN, phase B (6 scanners) | 0.557 | 0.467-0.643 | 10 | 0.100 |
| same-scanner reference (9 repeat people) | 0.689 | 0.422-0.933 | 9 | 0.050 |
| paired cross-scanner, same 9 people | 0.500 | 0.381-0.607 | 9 | 0.050 |
| drop (same - cross), paired | +0.189 | 0.011-0.352 (paired bootstrap) | 9 | - |
| shuffled-label control | 0.044 | 0.000-0.150 | 20 | 0.050 |
| derangement control | 0.033 | - | 20 | 0.050 |

Mean rank of the true match, cross-scanner n=20: 3.46 of 20.
Discriminative readouts, leave-one-scanner-out (phase A / phase B): logistic 0.90 / 0.90,
MLP 0.92 / 0.90, chance 0.10.
Sensitivity: PCA fit on all 165 images instead of gallery rows drops the n=20 arm to 0.213.

## What this can and cannot establish
- The match does travel: 0.53 against chance 0.05, and 0.90 against 0.10 for a classifier
  trained across scanners. Identity is not purely a property of the acquisition.
- It travels less well than within one scanner: +0.19 drop, interval excluding zero, wide.
- At n=20 a real drop and a noisy drop are close to indistinguishable in magnitude; the sign
  is supported, the size is not. The same-scanner reference is itself only 0.69, so the
  ceiling is set by this pipeline, not by biology.
- Nine people carry the same-versus-cross comparison; per-person rows in
  tables/table_repeat_persons.csv. Two of them (14230 same-scanner 0.0, 16974 0.2) are
  pipeline/registration failures, not evidence about identity.

## Files
commands.sh, environment.txt, inputs_sha256.txt, manifest_sessions.csv,
registration_params.jsonl, template_6mm.npy, results.json, predictions.csv,
predictions_repeats.csv, tables/*.csv, scripts/*.py, regenerate.sh, checksums.sha256.
Images and derived arrays are not redistributed; regenerate.sh re-downloads them.

## Sensitivity: volumes whose rigid registration failed
Rule fixed before looking at any recovery number: exclude a volume if registration NCC
< 0.25 or |rotation| > 30 degrees. 7 of 165 volumes fail (six of them NOT3GEM/NOT4GEP or
OXF3TRI first/repeat sessions; subjects 13192, 13305, 14221, 14230, 16745). Re-running
everything on the remaining 158 (scripts/sens.py, results_sensitivity.json):
- cross-scanner n=20, 4 shared scanners: 0.529, unchanged (no shared-scanner first session
  was excluded).
- phase A falls to n=6 people (0.478); phase B unchanged at 0.557.
- same-scanner reference 0.800 (5 of 7 people perfect), paired cross 0.555,
  drop +0.245 (paired bootstrap 0.064 to 0.383).
So the drop gets larger, not smaller, when the failed registrations are removed: the
same-scanner reference was the arm they damaged most. The direction is stable; the size
still moves with preprocessing choices, which is the honest limit at n=20 and n=7.
