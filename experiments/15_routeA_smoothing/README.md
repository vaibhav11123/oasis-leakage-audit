# 15 Route A smoothing test: does a blur reproduce the readout?

**Paper:** section 4, the smoothing test.
**Claim rows:** none. This run is a check on the readout chain, not a new number in the
paper; its figures are quoted in the write-up from the run and the row set is unchanged.

Model under test is the readout chain (24^3 from native RAW slices, 12^3 features, logistic
C = 1.0), not the CNN. The smoothing arm is the same chain with a Gaussian in front of it,
so sigma is the only thing that differs. Sigma is fitted on one half of the people and
everything that decides the verdict is measured on the other half, with AUROC and transfer
produced by the same script in the same run. The pre-registration was written and
timestamped at 09:00, before any number.

## What it establishes

On untouched people, the readout's AUROC and its transfer are preserved under Gaussian
smoothing out to 4 mm, in both representations and in both kernel dimensionalities, and at
every sigma in the pre-registered grid both gaps stay inside the pre-registered band
(AUROC within plus or minus 0.02, transfer within plus or minus 0.05). The chain is
therefore using coarse structure rather than fine detail, and smoothing is not a competing
explanation that a well-chosen sigma could establish.

The numbers, from `out/smoothing.log`, which carries every sigma row for all four arms:

| arm | model arm, untouched | smoothed, worst case over the grid | largest gap |
| --- | --- | --- | --- |
| 2D interior | AUROC 0.6221, transfer +0.452 | AUROC 0.6215 to 0.6306, transfer +0.443 to +0.452 | AUROC +0.009, transfer -0.009 |
| 2D full | AUROC 0.6117, transfer +0.418 | AUROC 0.6056 to 0.6129, transfer +0.415 to +0.433 | AUROC -0.006, transfer +0.015 |
| 3D interior | AUROC 0.6221, transfer +0.452 | AUROC 0.6219 to 0.6373, transfer +0.451 to +0.469 | AUROC +0.015, transfer +0.017 |
| 3D full | AUROC 0.6117, transfer +0.418 | AUROC 0.5988 to 0.6129, transfer +0.414 to +0.445 | AUROC -0.013, transfer +0.027 |

So the AUROC gap never leaves minus 0.013 to plus 0.015, and the transfer gap never leaves
minus 0.009 to plus 0.027. Those are the widest departures on the grid, and both stay
inside the band the pre-registration fixed: plus or minus 0.02 on AUROC and plus or minus
0.05 on transfer. Plus or minus 0.015 is a bound on AUROC only and not on transfer.

The gap is already zero at the smallest sigma. At 0.5 mm every arm sits within 0.004 of
the model on both outcomes, and the largest departure anywhere on the grid, the 3D full
arm's transfer at 4 mm, is plus 0.027 against a band of 0.05. The grid therefore contains no
width at which the smoothed chain is meaningfully worse or better than the model, which is
what makes this a negative result about smoothing rather than a parameter that went
unidentified.

At the fitted sigmas the paired bootstrap intervals are tight in three arms and wider in the
fourth: 2D interior AUROC -0.0001 [-0.0034, +0.0034] and transfer -0.0025 [-0.0073, +0.0020];
2D full +0.0002 [-0.0024, +0.0026] and -0.0026 [-0.0126, +0.0066]; 3D interior -0.0002
[-0.0034, +0.0032] and -0.0001 [-0.0071, +0.0067]; 3D full, fitted at 3.5 mm, -0.0121
[-0.0382, +0.0115] and +0.0218 [-0.0055, +0.0527].

## Three limits that travel with it

1. **Sigma is not identified.** The fitting-half AUROC falls monotonically as sigma grows in
   three of four arms, so the fit picks the smallest value on the grid, 0.5 mm, which is an
   edge hit and is reported as one; the grid was not extended, per the pre-registration. The
   fourth arm picks 3.5 mm from a curve that spans 0.003. The fit therefore gives no answer
   about the preferred width, and the test's result does not rest on it.
2. **The producer's code implements one clause of its own pre-registered rule backwards.**
   As computed, two arms read "smoothing explains the readout" and two read "inconclusive".
   Read against the wording, one arm reads explains and three are inconclusive: the model is
   ahead on AUROC in three of them, by 0.00007, 0.00022 and 0.01206, and the fourth, the 2D
   full frame, passes both clauses, point AUROC plus 0.00022 and point transfer minus 0.00257,
   with both intervals inside the band. Both readings are in the run's `verdict` field and both
   are reported here rather than the one that suits the argument.
3. **The comparator shares the model's architecture.** The smoothing arm is the same chain
   with a blur in front of it, so this test can show that the model does not need fine
   detail; it cannot show that a smoothing-only classifier reproduces the model. That would
   need a different baseline and a new pre-registration.

A fourth limit belongs beside them, and the package states it: the interior arm's
fitting-half AUROC is 0.5436, barely above chance, against 0.6221 on the untouched half, so
the interior readout is the unstable one, as the pipeline test also found.

## Files

Shipped: the pre-registration, the run's own README, the four scripts, the two hash lists,
the run log, the run's checksums, and the aggregate redaction of the run's JSON.

**One file ships redacted and four are withheld**, on the same rule as everywhere else in
this tree: per-person score tables, per-person label tables and data the OASIS agreement
permits redistribution of only under the same terms, which none of these satisfy.

`out/smoothing_aggregate.json` is the delivered `out/smoothing.json` with the per-person
arrays removed and nothing else touched. Three keys were dropped, each of them 36 times,
once per sigma, representation and mode: `p_untouched` (the per-person held-out score),
`y_untouched` (the label on each of those rows) and `m_untouched` (the per-person movement
on the transfer arm). Everything that remains is the delivered value for the delivered key,
unrounded: `sigmas`, the pixel spacings, the seed and tolerances, the population counts, the
per-sigma fitted-half and untouched-half AUROC and transfer for both modes and both
representations, and the four `verdicts` blocks with their paired intervals.

| hash | what it is |
| --- | --- |
| `cc00f1a3ac9ea2ef06569eef1e98bb0767c7b183de2739b7e9bbd3712fb3d140` | the delivered `out/smoothing.json`, as the producer wrote it and as `out/checksums.sha256` names it |
| `9937b969ede9600a8e2455e651590b3228f5c73ff1b1d01debce44196aff4d02` | `out/smoothing_aggregate.json`, the redaction that ships here |

A reader holding the delivered file can reproduce the redaction and check both hashes:

    python3 -c "import json,sys; d=json.load(open(sys.argv[1]));
    [e[r].pop(k,None) for m in ('2d','3d') for e in d['modes'][m] for r in ('interior','full')
     for k in ('p_untouched','y_untouched','m_untouched')];
    json.dump(d,open(sys.argv[2],'w'),indent=1)" smoothing.json smoothing_aggregate.json

| file | why it is out |
| --- | --- |
| `out/folds_smoothing.csv` | one row per subject with the CDR label and the fitting or untouched role |
| `inputs/manifest_routeA_162.csv` | the 162-person panel with a diagnosis on every row, the same file `12_routeA_predictive` withholds |
| `inputs/oasis_cdr.csv` | 235 subjects with their CDR label |
| `inputs/oasis_cross-sectional.xlsx` | the OASIS clinical workbook, which the OASIS-1 agreement does not allow to be redistributed |

`out/checksums.sha256` ships unmodified and names all fourteen delivered files. Running
`sha256sum -c` in this directory therefore reports three kinds of line, and every one of
them is expected: six files verify unchanged, the three scripts whose path defaults were
normalised for this tree report a mismatch (`code/cache_slices.py`, `code/smoothing_run.py`,
`code/write_folds.py`, and the substitutions are listed in `runs/path-normalisation.tsv`),
and five report as missing, which is `out/smoothing.json` plus the four withheld files. The
redaction above is a tenth file under a different name and is not in that list. A reader who
wants to re-run this package restores the four withheld inputs: the workbook from the
OASIS-1 page, the CDR column parsed from it, the panel manifest rebuilt from the selection
rule in `12_routeA_predictive`, and the fold table, which `code/regenerate_smoothing.sh`
regenerates and checks against the recorded hashes.

## Regeneration

`code/regenerate_smoothing.sh` takes an empty directory, fetches the twelve release discs
against `inputs/disc_sha256.txt`, rebuilds the 706-acquisition slice cache and verifies it
against `inputs/cache_sha256.txt`, re-runs the sweep, and compares both outputs against
`out/checksums.sha256`. The checksum half of that script was exercised on the producer's
machine; the full empty-directory pass is being run and its result will be added here when
it lands. Everything else is inside the package and the run is deterministic: seed 0, no
other randomness.

## Path normalisation

The scripts arrived with absolute run paths as environment-variable defaults. They were
edited only where a path is set, recorded in `CHANGES.md` entry 38 and in
`runs/path-normalisation.tsv`: the slice cache, raw and scratch directories, the output
paths and the two inputs now resolve through `OASIS_AUDIT_DATA_ROOT` (`<root>/smoothing/`)
and through this directory's own `inputs/`. No expression, seed, sigma, threshold or
hyperparameter was touched.
