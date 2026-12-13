# Runs: provenance, seeds, hashes

| path | what it is |
| --- | --- |
| `provenance/*.json` | one record per result from the write-up agent's pipeline: the command, the script version, the seed, the Python version and platform, and the sha256 of every input and output, with a null hash meaning the file was absent on that run. Six records: `table1_four_cells`, `table1_mcnemar`, `fig1_inflation`, `predictions_adapter`, `slice_aggregation`, `claim_table` |
| `delivered/table1_four_cells.csv` | the eleven Table 1 cells as `claims/claim_table.csv` carries them, so a row's provenance resolves to a file that holds its number instead of to a record of a command. Transcribed from the delivered `results/table1_four_cells.csv`, whose sha256 `13275b49cb17cd1dcbde93113954582dabdaaa78ca5a1d6f4da68003feca61c8` is pinned in `provenance/table1_four_cells.json`; that delivered file is not shipped, so this is a transcription and not a regeneration, and every value in it also appears in `docs/writeup.md` Table 1 and the sentence after it |
| `path-normalisation.tsv` | every literal path substitution made to the delivered code, by file, with counts. `CHANGES.md` renders it as a table |
| `seeds.md` | every seed, resample count and fold rule in the repository, by experiment |
| `checksums.sha256` | the repository's own manifest: sha256 of every shipped file except itself. `make check` verifies it and fails the build on a mismatch |

The per-run checksum manifests that arrived inside two run folders
(`experiments/06_identity_205_and_audit/out/*.sha256` and
`experiments/07_dallas/checksums.sha256`) are kept where they were delivered. They
name files that are not shipped, so they are provenance, not a checkable manifest.
