# 17 ON-Harmony cross-scanner: does the match travel with the person

**Paper:** none yet. ON-Harmony is not in the write-up as it stands and has no row in
`claim_table.csv`; this directory is here because the run happened, on the same terms as
`experiments/08_onharmony`, whose README says the same thing about its own arm.

`README_RUN.md` is the run owner's account. OpenNeuro ds004712 v2.0.1 (ON-Harmony), CC0, no
account: 20 participants, 165 T1w volumes, 3T, 1 mm isotropic, defaced whole heads, eight
scanner instances at five sites and three vendors, six scanners per person.

## What it does, in one paragraph

It re-runs the frozen `08_onharmony` pipeline on a fresh download and gets the published table
back to the digit, cross-scanner 1-NN 0.5292 at n=20 against chance 0.05, which is the check
that the pipeline here is the frozen one. On top of that it adds one readout, `pair_sim.py` and
`pair_sim_extra.py`, which scores ordered scanner pairs by same-person against different-person
cosine in the same frozen feature space: cross-scanner contrast +0.560 [0.495, 0.623], AUC
0.925 [0.892, 0.955] over 12 ordered pairs at n=20.

## What the README already records, and is not repeated here

Three things in `README_RUN.md` are load-bearing and easy to trip over, so they are named rather
than restated: the OASIS pipeline's brain-extracted space is unavailable on this machine, so
this arm registers defaced whole heads and skull, scalp and neck remain in the features; the
frozen PCA is fitted on the gallery rows, and fitted on all 165 volumes instead the cross-scanner
contrast is 0.000 and the AUC 0.505, so the result is conditional on that choice, with both
variants in `pair_sim.json`; and `scripts/register3_resumable.py` is the frozen `register3.py`
with two execution changes only, temporary-name-then-rename and a wall-clock budget that stops
between volumes, the registration itself untouched.

## What ships, and what does not

Shipped: `README_RUN.md`, `commands.sh`, `environment.txt`, `inputs_sha256.txt` (sha256 of all
165 volumes and all 165 sidecars), `manifest_sessions.csv` (165 rows: subject, session, scanner,
vendor, model, TR/TE/TI/FA, series, institution, sha256, registration parameters and NCC),
`results.json`, `pair_sim.json`, `analysis.log`, the package's `checksums.sha256`, and the seven
scripts including the frozen three.

Not shipped: `predictions.csv` and `predictions_repeats.csv`, the per-query predictions, one row
per person per gallery and query session with the predicted match, whether it was correct and
the rank of the true match. They are in the run archive, hashed in
`HELD_IN_RUN_ARCHIVE.sha256`: `predictions.csv` at
`1e0e69c1953a415fa1f3ea2c3346d85362a70c68500dae87d6cfad0d93343669` and
`predictions_repeats.csv` at `0ab6dc194592efc6d41741a0f724c7f5d6b97a33f0fa63dadd9d1dabcd0a3d86`.
The package's own `checksums.sha256` names them too, so `sha256sum -c` against either manifest
reports those two missing, which is the record of what is held rather than a corrupt package.
They are held for consistency with the rule this repository applies to every dataset, not
because they disclose something the dataset does not: which public subject attended which
scanner session is in ds004712 itself, which is open under CC0, and no clinical label is
attached to anything here. A repository that states one rule and then makes an exception for
whichever arm is permissive would be worth less than the files it released, so the line stays
where `07_dallas` drew it.
`results.json` and `pair_sim.json` do ship and do carry per-person rates and per-person cosine
summaries: those are the numbers the README reports, and the line drawn here is between the
summaries and the raw per-query predictions.

No images and no derived arrays are in this directory, as the folder was delivered: no NIfTI, no
`.npy`, no `.npz`. The volumes are public under CC0 and the downloader fetches them.

## Where the arms' bootstrap intervals live

They are in `analysis.log`, not in `results.json`, and that trips up anyone reading the JSON.
`scripts/analysis.py` stores `same_ci` and `cross_ci`, and both of those are the nine-person
repeat arm. For X4, XA, XB and X4_allfit the interval is computed inside the print statement at
the end of the script rather than assigned, so it exists only as the printed line: X4
0.4291666666666667 to 0.6291666666666667, XA 0.3966666666666666 to 0.5533333333333335, XB
0.4666666666666667 to 0.6433333333333333, X4_allfit 0.12916666666666668 to 0.2958333333333334.
Each is `boot_mean` on that arm's per-person rates, 10,000 resamples, seed 7, the same function
that produces `same_ci` and `cross_ci`. Recomputing X4's from the run's own per-query predictions
returns the same pair to the last digit: a per-person rate from `predictions.csv`, 240
person-queries over 20 people and 12 ordered pairs, then that bootstrap. `predictions.csv` is in
the run archive rather than this directory, so a reader can check the interval against the log
line but cannot rebuild it from the shipped files alone.

## Regenerate

    export OASIS_AUDIT_DATA_ROOT=/path/to/root     # images under $ROOT/onharmony/img
    bash commands.sh

It downloads the 165 T1w volumes and sidecars from
`https://s3.amazonaws.com/openneuro.org/ds004712/`, then extracts (about 36 s), registers (about
4 min on 1 CPU), runs the analysis (about 45 s) and the pair readout (about 20 s). Unlike the
sweep in `16_cnn_reconstruction_sweep`, this needs no account and no 1.3 GB archive: the bucket
is public, and the paths are in the downloader.

`regenerate.sh` is not in this directory and is not needed: `commands.sh` is the whole route,
and it is the run owner's own file.
