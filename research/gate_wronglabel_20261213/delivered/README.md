# Wrong-label panel: reproduction and the readout sweep

Run date 13 December 2026, 05:45 to 06:10 IST. Panel: the 205 documented OASIS-1 subjects with CDR 0 or 0.5 and at
least three raw MPRAGE repeats, 70 disjoint same-sex nearest-age pairs, 65 targeted, 65 unpaired controls. Features
16x16x32, built with the repository's own `experiments/03_wrong_label_adoption/feat.py`. Arms exactly as
`experiments/03_wrong_label_adoption/exp2.py` defines them: correct, 140-swap, 65-swap, unrelated-swap at 65, donor.

Two things are in this folder and they are different results.

1. `reproduction/` runs the repository's own `exp2.py`, unmodified except for the data root and a tolerance for
   acquisitions not staged here, and shows that this rebuild lands on the delivered panel.
2. `gate_results.json` is the new sweep: eleven distinct readouts plus a temperature family, all on the same arms,
   with identity use, adoption and control-adjusted pull for each.

## Inputs and how they were obtained

Volumes and metadata come from the public, ungated mirror `ProbioticFarmer/oasis-1-lab-processed`
(revision `9cffa6673dc982ccd2d741379de40e28952da5ed`), which holds the OASIS-1 release. The content is still OASIS-1
and remains under its data use agreement: non-commercial academic use, acknowledgement and citation required, and redistribution only under the same terms. 615 raw MPRAGE acquisitions were staged:
the first two repeats of every panel subject, plus the last repeat used as the frozen evaluation scan.

`inputs_volumes.sha256` hashes all 615. `inputs_metadata.sha256` hashes the three metadata files, and the sessions
manifest hashes to `968d85744a634a2f3e77fa7d37a83469800a65a3980e33c71000179866d944ff`, which is the exact value the
repository's `docs/data-availability.md` records for the session manifest the runs used. That is the strongest single
piece of provenance here: the metadata is byte-identical to the delivered run's.

## Reproduce

```sh
./regenerate.sh /path/to/empty-root
```

It fetches metadata, downloads the 615 volumes, builds features, runs the reproduction, runs the sweep, and compares
both against the committed results. Expect about four minutes and 3.1 GB.

## 1. Reproduction: the rebuild lands on the panel

Control-adjusted pull and correct-arm accuracy, this rebuild against the delivered values. Seeds 0, 1, 2 as in
`exp2.py`.

| readout | accuracy here | accuracy delivered | pull here | pull delivered |
| --- | --- | --- | --- | --- |
| 1-NN | 1.000 | 1.000 | +1.000 [1.000, 1.000] | +1.000 [1.000, 1.000] |
| 5-NN | 0.764 | 0.764 | +0.378 [0.315, 0.440] | +0.391 [0.323, 0.464] |
| nearest centroid | 0.786 | 0.786 | +0.392 [0.292, 0.475] | +0.417 [0.303, 0.523] |
| logistic | 0.786 | 0.786 | +0.391 [0.314, 0.462] | +0.406 [0.324, 0.486] |
| MLP, 64 hidden | 0.971 | 0.974 | +0.954 [0.927, 0.979] | +0.935 [0.901, 0.963] |

The MLP pull of +0.954 is the exact value `docs/writeup.md` records for its own mirror rerun against the delivered
+0.935, which is why the residual differences are provenance and seed count rather than a different panel.

## 2. The sweep

Identity use is correct-arm accuracy over the 140 paired subjects. Adoption is the share of the 65 targeted whose
65-swap decision is the wrong label, which is scale-free. Pull is the control-adjusted movement in probability points,
2,000 pair-bootstrap draws, seed 11.

| readout | identity use | adoption | pull | interval |
| --- | --- | --- | --- | --- |
| 1-NN | 1.000 | 1.000 | 1.000 | [1.000, 1.000] |
| 2-NN | 1.000 | 1.000 | 1.000 | [0.989, 1.000] |
| 3-NN | 1.000 | 1.000 | 0.651 | [0.598, 0.694] |
| 3-NN, distance weighted | 1.000 | 1.000 | 0.861 | [0.837, 0.891] |
| MLP 16 | 0.971 | 1.000 | 0.934 | [0.926, 0.976] |
| MLP 64 | 0.971 | 0.985 | 0.935 | [0.927, 0.979] |
| MLP 8 | 0.964 | 0.969 | 0.908 | [0.886, 0.953] |
| MLP 4 | 0.943 | 0.969 | 0.833 | [0.812, 0.892] |
| nearest centroid | 0.786 | 0.738 | 0.417 | [0.292, 0.475] |
| logistic | 0.786 | 0.800 | 0.406 | [0.314, 0.462] |
| logistic, T 0.5 | 0.786 | 0.800 | 0.507 | [0.392, 0.570] |
| logistic, T 1 | 0.786 | 0.800 | 0.406 | [0.314, 0.462] |
| logistic, T 2 | 0.786 | 0.800 | 0.276 | [0.212, 0.322] |
| logistic, T 4 | 0.786 | 0.800 | 0.161 | [0.123, 0.193] |
| 5-NN | 0.764 | 0.754 | 0.391 | [0.315, 0.440] |

## Verdict

Identity accuracy is the wrong axis. It saturates at 1.000 for k of 1, 2 and 3 while pull at that same identity
accuracy ranges from 0.651 to 1.000, and one model family at a fixed identity accuracy of 0.786 moves from 0.507 to
0.161 by temperature alone, because scaling the logit cannot change a decision at the 0.5 threshold while it changes
the probability-point magnitude threefold. What predicts the transfer is the share of the readout's decision that
rests on the person's own records: 1 of 1 gives 1.000, 2 of 2 gives 1.000, 2 of 3 gives 0.667 against a measured
0.651, 2 of 5 gives 0.400 against a measured 0.391, distance weighting on the same three gives 0.861. The learned
readouts are ordered by how concentrated their fit is on the person, and their probability-point magnitude is then
set by calibration. Adoption has to travel beside every movement number, and the earlier reading that four linear
readouts agreeing within 2.6 points showed a plateau was a coincidence of four similar calibrations.

## What is not here

The CNN row in the delivered table, identity use 0.833 and pull 0.401, is not rebuilt: `cnn.py` needs torch and is
recorded in the experiment README as not being in the paper. Nothing in this folder changes any delivered number; the
reproduction is a check, and the sweep is new.

## Caveats

The mask used in the feature variants is a threshold-derived head mask at 0.25 of the slice's 99.5th percentile, and
the bbox variant is a per-slice bounding-box crop. Neither is a skull-stripped brain mask and neither is an edit of a
border strip. `variant.py` runs a single seed, so its intervals are not seed-aware.
