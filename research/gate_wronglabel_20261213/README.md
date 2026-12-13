# gate_wronglabel_20261213

Delivered 13 December 2026 as `gate_wronglabel_20261213/` inside
`oasis_wronglabel_20261213.tar.gz`. The archive arrived with this folder and
`interventions_20261213/`, and with a `path3_out/` that was superseded; that copy is not
migrated here and `research/path3_out/` holds the corrected archive instead.

`delivered/` is the folder as delivered. `config.json` pins the sha256 of 25 of its 27 files,
withholds two, and records one correction:

| what | why |
| --- | --- |
| withheld: `scores_per_subject.csv` and `rerun_out/scores_per_subject.csv` | per-subject decisions for 140 OASIS-1 subjects. The repository does not publish subject rows. Both files are in the delivered archive at the sha256 recorded in `config.json` under `withheld`. |
| corrected: `code/verify.py` | it printed the `d3m` field under the label "MLP pull", where the pull is the `diff` field. The label was fixed on 13 December 2026 and the comparison was not touched. The original sha256 is under `delivered_edits`. |

`delivered/checksums.sha256` lists `scores_per_subject.csv`, so that manifest verifies against
the archive and not against this tree. It also fails on `code/fetch_meta.py`, which was edited
after it was written; `spec.md` records that, and the pins cover every file either way.

## What it holds

| path | what it is |
| --- | --- |
| `delivered/gate_results.json` | the new sweep: eleven readouts plus a temperature family on five arms, with identity use, adoption, control-adjusted pull and a 2,000-draw interval for each |
| `delivered/reproduction/` | the repository's own `exp2.py`, unmodified except for the data root, and what it printed |
| `delivered/rerun_out/` | the sweep re-run into a second directory, for comparison with the first |
| `delivered/code/` | the metadata fetch, the volume download, the feature build, the sweep and the delivered verifier |
| `delivered/regenerate.sh` | the whole run from an empty root: metadata, 615 volumes, features, reproduction, sweep, compare |
| `delivered/inputs_volumes.sha256` | hashes of all 615 staged volumes |
| `delivered/upstream.json` | the mirror and the revision the volumes came from |

## Provenance

The volumes come from `ProbioticFarmer/oasis-1-lab-processed` at revision
`9cffa6673dc982ccd2d741379de40e28952da5ed`, a public ungated mirror. The content is OASIS-1
and stays under its data use agreement: non-commercial academic use, redistribution only under the same terms. The sessions
manifest hashes to `968d85744a634a2f3e77fa7d37a83469800a65a3980e33c71000179866d944ff`,
which is the value `docs/data-availability.md` records for the manifest the delivered runs
used, so the metadata is byte-identical to the delivered run's.

The rerun is not a claim about the code being reproducible from scratch: it is the same code
on the same staged volumes, and it wrote a byte-identical `gate_results.json` and a
byte-identical `scores_per_subject.csv`.

## Regenerate

```sh
make probe-verify NAME=gate_wronglabel_20261213   # the delivered values, no data needed
python3 research/gate_wronglabel_20261213/run.py --target /path/to/empty-root
```

`run.py` needs network access, about 3.1 GB and about four minutes. `make check` never runs
it; it runs `verify.py`.

## Claim rows

N15, N16, N17, N18, N19, T01, T02, T03, T04. The reproduction and the sweep both land on the
delivered Table 2 cells: 1-NN at 1.000 adoption and 1.000 pull, 5-NN at 0.754 and 0.391,
nearest centroid at 0.738 and 0.417, logistic at 0.800 and 0.406, MLP at 0.985 and 0.935.
The intervals are not the delivered ones: this sweep's 5-NN interval is [0.315, 0.440] where
N19 carries [0.323, 0.464], and its MLP interval is [0.927, 0.979] where T04 carries
[0.901, 0.963]. Same point estimates, different bootstrap draws.

## What it cannot claim

The sweep is new work and backs no claim row of its own: nothing in the claim table carries
0.651, 0.861, 0.507 or 0.161. The CNN row is not rebuilt. The delivered `checksums.sha256`
does not verify; `spec.md` says which file and why, and no value is affected.
