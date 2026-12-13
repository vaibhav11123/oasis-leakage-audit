# 12 The pre-registered magnitude test

**Paper:** section 4, the paragraph that begins "That second half is a failed hypothesis".
**Claim rows:** F01-F10.

One run, `routeA-predictive-20261212`. `PRE_REGISTRATION_predictive.md` was written at 07:10
IST on 12 December, before any number from this test existed, and is shipped as it was
written. `README_RUN.md` is the run's own account and comes first; this page only says what
the tree does with it.

## The six brain-interior numbers are not a clean negative effect

Read this before quoting any of them. In the brain-interior arms the relation is **not
estimable** at 80 training people: the logistic fit saturates, the movement in the training
half becomes nearly constant, the fitted slope explodes, and out-of-sample R squared comes
out at minus 41, minus 11,342, minus 201,500, minus 240,000 and so on. Those are not
measurements of a large negative association. They are what a saturated fit produces when
the quantity it is asked to predict has almost no variance left to explain, and
`out/predictive.json` carries the slope and the training-half and held-out means that show
the blow-up.

The six full-frame numbers are the readable half of the result: R squared of minus 0.170 and
plus 0.046 on the export, minus 0.166 and plus 0.028 on the native RAW frame, minus 0.219 and
plus 0.030 per acquisition, with the median over twenty alternative pair-level splits
negative in every case. That is the failed hypothesis the paper reports: direction predicts
who flips, magnitude does not.

## Two packages, not one

This directory holds two runs that back different claims in the same section:

- The predictive test in this directory, whose code, pre-registration, fold assignments and
  aggregate metrics are here. It answers whether magnitude predicts a held-out person: it
  does not.
- `raw_magnitude/`, the native-voxel run. It answers whether the association is mechanically
  forced by the shared held-out scan (it is not) and whether it survives replacing the JPEG
  export with native RAW voxels (it does, with the interior arm as the one to trust). It also
  carries the two limits on any comparison between the pipelines: the export's intensity rule
  is not pinned, and its provenance is unknown beyond the plane-for-plane match.

Neither package replaces the other and neither moves a claim row: F01 to F09 are backed by the
predictive test, and the raw run backs the geometry and robustness statements the paper makes
in prose.

## What these rows are backed by, and what one of them is not
F01 to F09 are `regenerated` in `claim_table.csv`, and the file that reproduces them is
this package, held outside the repository rather than checked into it. F10, the note that
the first version of the run refitted the logistic inside the held-out half, is `quoted`
and unbacked: the package does not record that version, and nothing here should be read as
documenting it.

One sentence in the delivered documents is wrong and is left standing as delivered:
`PRE_REGISTRATION_predictive.md` and `README_RUN.md` both say the split keeps "the 81/81
class balance" in both halves, which is impossible when the halves are 80 and 82 people.
What the run actually does, and what the paper and claim row F02 now say, is that each half
keeps its own class balance: 40 pairs against 41, 80 people against 82. The frozen
pre-registration is shipped as written, so the slip stays visible rather than being tidied
after the fact.

## What is here

| file | what it is |
| --- | --- |
| `PRE_REGISTRATION_predictive.md` | the thresholds and the design, written before the run |
| `README_RUN.md` | the run's own account, including its proposed F01-F12 mapping |
| `code/predictive.py` | the test as it ran, numpy and scikit-learn only |
| `code/extract_raw.py`, `code/driver.py` | the RAW feature build and the driver over the twelve discs |
| `code/regenerate_predictive.sh` | the end-to-end rebuild and re-run, with a checksum comparison at the end |
| `inputs/disc_sha256.txt` | the twelve release discs, pinned |
| `inputs/volraw_sha256.txt` | the 633 RAW feature files the run consumed, pinned |
| `out/predictive.json` | every metric: both directions of the primary split, bootstrap intervals, the twenty alternative splits |
| `out/folds.csv` | the fold assignments: every split seed, every person, train or test |
| `out/run.log` | stdout of the run |
| `out/checksums.sha256` | the run's own manifest, naming every file in the package |

## What is not here, and why

Three files of the package are withheld, and the consequence has to be stated rather than
left for a reader to discover:

- `inputs/manifest_routeA_162.csv` is the 162-person panel with a diagnosis class on every
  row. It is a per-subject table from OASIS-1, which is under a data use agreement under which
  redistribution is permitted only under the same terms, which a public repository cannot satisfy, so
  this repository ships no such table for any dataset.
- `inputs/features_12cubed_routeA.npz` is the frozen 12-cubed feature array, 5.3 MB of
  derived features, which this repository does not ship either.
- `out/predictions_oos.csv` is the per-person held-out predictions, one row per person with
  their label on it. Same reason.

So `README_RUN.md`'s "yes, it re-runs from this package alone" is true of the package as it
was delivered and **not true of this directory**: a re-run needs the panel table and the
feature array restored, and `code/regenerate_predictive.sh` reads both from `inputs/`.
Everything else the run needs is here, and `out/checksums.sha256` names the three withheld
files, so it is provenance rather than a checkable manifest, the same treatment as `06/out`,
`07` and `11_official_mlp_rebuild`.

## The external dependency, stated where dependencies are stated

The two RAW arms are built from the twelve OASIS-1 cross-sectional release discs, about
18 GB compressed, downloaded from `download.nrg.wustl.edu` and hash-verified one at a time
against `inputs/disc_sha256.txt`. They need an OASIS account, they are not shipped, and
`code/regenerate_predictive.sh` fetches and verifies them itself. `docs/data-availability.md`
lists them with their hashes.

## Re-running

    bash experiments/12_routeA_predictive/code/regenerate_predictive.sh /path/to/workdir

It downloads and verifies the twelve discs, rebuilds the 633 RAW feature files, re-runs the
test, and compares `predictive.json`, `folds.csv` and `predictions_oos.csv` against
`out/checksums.sha256`. The run is deterministic: seeds 0 and 100 to 119, no other
randomness. With the three withheld files restored it reproduces all three outputs
byte-identically; without them it stops at the first missing input, which is the honest
failure rather than a silent one.
