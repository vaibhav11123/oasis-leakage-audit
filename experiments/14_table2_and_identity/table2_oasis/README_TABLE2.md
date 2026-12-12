# Table 2 (T01-T04) regenerated from the public mirror the run actually read

Run 2026-12-12. `exp2.py` and `feat.py` are copied unmodified from
`experiments/03_wrong_label_adoption/`; only the data root differs. Nothing was tuned.

## Why this can run at all

`docs/data-availability.md` says the Hugging Face mirror
(`ProbioticFarmer/oasis-1-lab-processed`) needs an account and that its terms are
unrecorded. It does not: the dataset API reports `"private": false, "gated": false`,
so the volumes are fetchable with no credentials, and its manifest carries exactly the
columns `exp2.py` reads. The 205-panel subset resolves to 205 sessions (135 CDR 0,
70 CDR 0.5) and 796 raw volumes, which is the input the run used.

## Result

| row | quantity | published | regenerated | verdict |
| --- | --- | --- | --- | --- |
| T01 | 1-NN adoption, targeted (65) | 1.000 | 1.0000 | reproduced |
| T01 | 1-NN adoption, untouched (75) | 0.000 | 0.0000 | reproduced |
| T02 | centroid adoption, targeted | 0.738 | 0.7385 | reproduced |
| T02 | 5-NN adoption, targeted | 0.754 | 0.7538 | reproduced |
| T02 | logistic adoption, targeted | 0.800 | 0.8000 | reproduced |
| T02 | MLP adoption, targeted | 0.985 | 0.9846 | reproduced |
| T03 | MLP adoption, untouched | 0.040 | 0.0400 | reproduced |
| T03 | centroid adoption, untouched | 0.200 | 0.2000 | reproduced |
| T03 | logistic adoption, untouched | 0.213 | 0.2133 | reproduced |
| T03 | 5-NN adoption, untouched | 0.227 | 0.2267 | reproduced |
| T04 | MLP control-adjusted movement, targeted | +0.935 [+0.903, +0.962] | +0.954 [+0.927, +0.979] | moves, +0.019, intervals overlap |

Every adoption cell reproduces to three decimals. The one movement row sits 0.019
higher than published with a wider interval; the published point estimate falls inside
the regenerated interval and the regenerated point estimate falls inside the published
one, so this is a shift within noise, not a contradiction.

Neighbouring row, not one of the nine, recorded because it disagrees: the untouched
movement (N32) reproduces for 1-NN (0.000) and is close for 5-NN (+0.008 against
+0.027), but centroid and logistic come out at +0.070 and +0.071 against published
-0.066 and -0.085, a sign disagreement on the same arm and the same subjects. T01-T03
matching exactly says the pipeline is the same one, so this looks like a definition
difference in that column rather than a run difference; it is flagged, not resolved.

## Design as run

`panel_definition.md` in full: 70 disjoint same-sex nearest-age pairs from the 70 CDR 0.5
subjects, 65 targeted drawn by `default_rng(7).choice(pset, 65)`, 65 unpaired controls as
the donor and unrelated-swap pool, training acquisitions mpr-1 and mpr-2, evaluation
acquisition the last raw repeat. Readout fits averaged over seeds 0, 1 and 2; MLP 64
components, 400 Adam epochs, lr 1e-2, L2 1e-3; bootstrap `default_rng(11)`, 2,000 draws
over the 70 pairs.

## Inputs, hashes

| item | value |
| --- | --- |
| mirror | `https://huggingface.co/datasets/ProbioticFarmer/oasis-1-lab-processed` |
| API check | `GET /api/datasets/ProbioticFarmer/oasis-1-lab-processed` -> `"private": false, "gated": false, "disabled": false` |
| manifest | `metadata/sessions.parquet`, 436 rows, sha256 `968d85744a634a2f3e77fa7d37a83469800a65a3980e33c71000179866d944ff` |
| raw volumes | 796 files, 4.0 GB; sha256 of the sorted per-file hash list `86c8406e5c130a19b13e221da545312a4a34864ac8b1d23bd383b7ba0cfcf5f5` |
| feature arrays | 796 `.npy`, 16x32x32 float16, 29 MB; sha256 of the sorted list `5ce7e6f34d9539514eba8cd99da0c7b268d1111404204bd06a0455557ae02bd3` |

Nothing from the mirror is redistributed here, and the per-subject score files
(`scores_per_subject.csv`, `label_swaps.csv`, `split_manifest.csv`) stay in the run
folder, out of any package.

## Regeneration test, 2026-12-12

Run once from a fresh empty directory (`regenerate.sh /downloads/runs/regen_table2`),
which re-downloaded the 796 volumes, rebuilt the feature arrays and re-ran `exp2.py`.
Result: `results_final.json` identical to 1e-12 on every float in both the main run and
the positive control, `scores_per_subject.csv` byte-identical, and the 796 feature
arrays byte-identical (combined hash `5ce7e6f3...02bd3` both times). The test was
interrupted once by a machine pause and resumed from the files already on disk.
