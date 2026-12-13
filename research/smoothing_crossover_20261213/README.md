# smoothing_crossover_20261213

The crossover run's smoothing arms, re-measured on the public Kaggle OASIS-1 JPEG export with
the repository's own code. It answers one question: do `V01`, `V02`, `V03`, `V04`, `N25` and
`N41` reproduce?

They do, all six, at the precision each row writes.

## What was missing, and what this is

The six rows are the smoothing arms of the 2026-12-12 crossover run. The tree held the sigma-0
two-by-two panel (`experiments/20_crossover_mechanism`) and nothing else from that run, and the
rows carried `unverified` provenance because the run's own outputs were never kept. The code,
however, was never missing: `experiments/04_smoothing_tolerance/` carries the run's
`extract.py`, `analyze.py`, `boot.py` and `route_a.py`, which is where the sigma work lives.
This probe calls those four scripts, unmodified, with their own defaults, on the same public
input the sigma-0 results use, and writes the numbers they produce.

**Nothing was reconstructed.** The one thing this probe adds is a 12-way split of the
extraction step so it fits inside a shell call; `extract.py` already takes a shard index and a
shard count, and the shards are disjoint, so the volumes are the ones a single call would write.

## The rerun, arm by arm

| row | the row says | this run gives | verdict |
| --- | --- | --- | --- |
| V01 | full-frame logistic transfer 0.946 to 0.411 at sigma 0 and 8 | 0.9460 to 0.4112 | reproduced |
| V02 | unseen-person AUROC 0.830 smoothed vs 0.834 baseline | 0.8297 vs 0.8344 | reproduced |
| V03 | sigma-4 AUROC cost minus 0.064 and minus 0.066, both intervals exclude zero | minus 0.0643 [-0.1156, -0.0155] and minus 0.0661 [-0.1248, -0.0061] | reproduced |
| V04 | sigma-6 transfer 0.336 and 0.446; AUROC minus 0.02 and minus 0.00 | 0.3361 and 0.4457; minus 0.0205 and minus 0.0018 | reproduced |
| N25 | the same row with its upper bounds, +0.026 and +0.060, and the 0.20 / 0.02 bars | +0.0260 and +0.0596; bars unchanged | reproduced |
| N41 | baseline AUROC 0.777 on 58 pairs and 0.758 on 81 pairs | 0.7769 and 0.7580 | reproduced |

The full grid, for a reader who wants the shape rather than the six rows:

| representation | sigma 0 | 4 | 6 | 8 |
| --- | --- | --- | --- | --- |
| full, transfer | 0.946 | 0.659 | 0.500 | 0.411 |
| interior, transfer | 0.924 | 0.729 | 0.588 | 0.488 |
| full, cohort AUROC | 0.834 | 0.771 | 0.824 | 0.830 |
| interior, cohort AUROC | 0.840 | 0.798 | 0.831 | 0.824 |

The sigma-4 AUROC cost is larger than the sigma-6 cost on both representations
(`outputs/boot.json`: minus 0.064 against minus 0.021 interior, minus 0.066 against minus 0.002
full; `outputs/route_a.json` shows the same ordering on 81 pairs). That is why V03 reports a
real loss and V04 reports a bounded absence, and it is the same ordering the border probe
already found on the widened panel.

## What this run cannot claim

- **It is not the 2026-12-12 run.** That run's outputs were never kept, so a reproduction here
  is a second measurement that agrees with the row, not the first measurement recovered. Where
  a row had disagreed, the original would still have been the original.
- **The environment is not the pinned one.** Python 3.10.12, numpy 2.2.6, scipy 1.15.3,
  scikit-learn 1.7.2, pillow 12.3.0, against the pinned 3.10.22. The logistic readout is
  deterministic given the fixed partition, and `20_crossover_mechanism/RUN_pinned_v2.md`
  records that only the MLP moved between environments, so a version difference is not expected
  to move these rows. That is an expectation, not a check.
- **Sigma is in voxels of the 24^3 grid, not millimetres.** `analyze.downsample` blurs before
  the block mean and no spacing is divided out. `experiments/04_smoothing_tolerance/README.md`
  records the unit and an estimate of what it would be in millimetres; the estimate is not a
  measurement and is not repeated here.
- **The panels are capped by the export.** 58 pairs is every very-mild subject, 81 pairs is
  every dementia subject; the 0.02 tolerance is not resolvable at either size, which is what
  `NOTES_tolerance.md` works out and what V04's note already says.
- **Only the logistic readout was run.** The claim rows name the logistic readout. The MLP,
  1-NN, 5-NN and nearest-centroid arms of the same script are not measured here, so nothing in
  this probe says anything about them.

## Files

| file | what it is |
| --- | --- |
| `spec.md` | the question, population, statistic, decision rule and falsifiers, written before the run; section 6 is the declared values |
| `config.json` | every parameter, the input hashes, the four code pins, the per-row claim mapping, and the sha256 of every output |
| `run.py` | calls the four scripts and writes the four outputs |
| `verify.py` | checks the declared values, the six rows against the table, the code pins and the sigma-4/sigma-6 ordering |
| `outputs/arms.json` | `analyze.py` per representation and sigma: transfer, control, adoption, cohort AUROC and balanced accuracy |
| `outputs/boot.json` | `boot.py`: the sigma-6 primary and sigma-4 secondary paired tests on 58 pairs |
| `outputs/route_a.json` | `route_a.py`: the same on the 81-pair widened panel |
| `outputs/claim_rows.json` | each of the six rows against this run, clause by clause, with the verdict |

## Regenerating it

```sh
export OASIS_AUDIT_DATA_ROOT="$HOME/oasis-audit-data"
mkdir -p "$OASIS_AUDIT_DATA_ROOT/kaggle"
curl -fL -o "$OASIS_AUDIT_DATA_ROOT/imagesoasis.zip" \
  'https://www.kaggle.com/api/v1/datasets/download/ninadaithal/imagesoasis?datasetVersionNumber=1'
printf '%s  %s\n' 441c77909d9d6c791bd9e7098786f0dcdac8a744498727763e1c3ecec5c9b3d0 \
  "$OASIS_AUDIT_DATA_ROOT/imagesoasis.zip" | sha256sum -c -
unzip -q "$OASIS_AUDIT_DATA_ROOT/imagesoasis.zip" -d "$OASIS_AUDIT_DATA_ROOT/kaggle/"
python3 research/smoothing_crossover_20261213/run.py
python3 research/smoothing_crossover_20261213/verify.py
```

Extraction took 5.3 minutes for 1,417 acquisitions on one core; the measurement after it took
43 seconds. The run is deterministic: every seed is a script default, recorded in
`config.json`. `run.py` drops `analyze.py`'s wall-clock `secs` field before writing
`outputs/arms.json`, because that field is not a measurement and would otherwise make an
identical run differ; with it gone the four outputs are byte-identical between runs, and their
sha256 is pinned in `config.json`, so `verify.py` fails if any of them moves.
