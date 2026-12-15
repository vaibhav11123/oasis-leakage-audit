# path3_out

Delivered 13 December 2026 as `path3_out/` in `oasis_path3_out_20261213.tar.gz`, sha256
`04cb6590302dae569a768054ec1a3266ce9d721c78b5bb60ccbbc92c4b2e4b3e`. Ten files at the top
level of `path3_out/`, flat. This archive supersedes an earlier one in which the corrected
README sat inside `path3_out/path3_out/` while the top-level README was the old one.

`delivered/` is the archive as delivered. `config.json` pins ten of its 11 files and withholds
one: `scores_per_subject.csv`, which carries per-subject vote fractions for 140 OASIS-1 subjects
with their ids. Those rows live in the archive, at the sha256 recorded under `withheld`, and
`run.py --archive` takes them from there. The archive's own `checksums.sha256` lists that file,
so it verifies against the archive and not against this tree.

## What it holds

| path | what it is |
| --- | --- |
| `delivered/results.json` | per-condition vote fractions, the vote counts, the three effects, and the `corrections` block |
| `delivered/scores_per_subject.csv` | the retained per-subject scores: three conditions, direction, pair index, targeted flag |
| `delivered/recomputed.json` | the three effects recomputed from the CSV by `recompute_from_scores.py`, the canonical intervals |
| `delivered/signflip_matched.json` | the sign-flip test on the 33 matched subjects |
| `delivered/permutation_reference.json` | four reference distributions, and the withdrawn permutation under `withdrawn` |
| `delivered/path3.py` | the run |
| `delivered/recompute_from_scores.py` | the recomputation a reader can re-run on the retained scores |
| `delivered/permutation_reference.py` | the four reference distributions, from the same CSV |

## Provenance

The same 796 staged volumes and `sessions.parquet` as `research/gate_wronglabel_20261213`,
whose `delivered/inputs_volumes.sha256` hashes all 615 panel volumes and whose README carries
the metadata manifest hash. Features are 16x16x32 arrays from the repository's own
`experiments/03_wrong_label_adoption/feat.py`.

## The archive is not on this machine

Checked 2026-12-15: `oasis_path3_out_20261213.tar.gz` is absent from the data root and from the
rest of the disk, so two checks named in the ticket cannot run here and neither is reported as done.

- the withheld file's hash: `delivered/scores_per_subject.csv`, sha256
  `21cf5a8358a5290453c59fd66d9ceb330a83aad914aa2bcd8a098d92bb0c569a`, verifies only against the
  archive's own `checksums.sha256`, and only when the archive is in hand
- `run.py --archive`, the replay of the three effects from the retained scores

What does run here, and it closes both: `run.py --out` re-runs the delivered `path3.py` against the
retained per-block features in the private data root and reproduces `scores_per_subject.csv` byte for
byte. Its sha256 is `21cf5a8358a5290453c59fd66d9ceb330a83aad914aa2bcd8a098d92bb0c569a`, which is the
hash the delivery recorded for that withheld file, so the check the absent archive blocked now
passes without it. `recomputed.json` and `permutation_reference.json` come back identical to the
delivered copies, all four reference distributions included. The whole run takes 25 seconds and
needs `sessions.parquet` plus the 796 feature arrays, 29 MB, both already in the data root. This is
a score replay of retained scores and features, not a fresh fit.

`make probe-verify NAME=path3_out` also passes, 37 values, 0 problems, covering the ten delivered
files present in this tree.

## Regenerate

```sh
make probe-verify NAME=path3_out
# recompute from the delivered archive, no data root needed:
python3 research/path3_out/run.py --archive oasis_path3_out_20261213.tar.gz
# or re-run the readout against the staged volumes:
python3 research/path3_out/run.py --out /path/to/out
```

The archive route takes `scores_per_subject.csv` out of the tarball, checks it against the
sha256 in `config.json`, and runs the two recomputations on it. It reproduces
`delivered/recomputed.json` exactly, which is how the withheld rows stay reproducible without
being published. `make check` runs `verify.py`, which needs no data at all.

## Claim rows

N19. Its point estimate is 0.391 and this run's all-65 effect is 0.3908, the same quantity
for the 5-NN readout. The interval is not the row's: N19 carries [+0.323, +0.464] and this
run gives [0.318, 0.468] over 2,000 pair-bootstrap draws at seed 11, recomputed from the
retained scores. Same point estimate, different draws, and the row's interval traces to no
run file in this repository.

No claim row carries 0.200, 0.5875, 0.689 or 0.702. The decomposition that makes 0.200 the
defensible magnitude, and the sign-flip that stands behind it, are this probe's own result
and have nowhere to live in `claims/claim_table.csv` yet. That gap is the reason the registry
exists: a reader who wants the 0.200 finds it here, and the table does not pretend to carry it.

## What it cannot claim

A label permutation. None is computable from the retained scores, because the three
conditions that were run are all the CSV holds. The withdrawn pair-level permutation (null
0.134, p 0.033) and the own-record component derived from it (0.066) do not reproduce under
any scheme and must not be quoted.
