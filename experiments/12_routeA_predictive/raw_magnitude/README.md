# The native-voxel magnitude run

The second package for experiment 12, beside the predictive one and not replacing it. It
backs two claims the paper makes about the magnitude association: that the association is not
mechanically forced by the shared held-out scan, and that it survives replacing the Kaggle
JPEG export with OASIS-1 native RAW voxels. `RUN.md` is the run's own account and is the
authority on what it did; this page says what the tree does with it.

## What it establishes

- **Not mechanically forced.** Four constructions separate the shared scan from a real
  similarity weighting, including one where the similarity is rebuilt from a spare acquisition
  that is never a training row, and one where the whole probe is re-run with the spare as the
  held-out scan so neither quantity touches the original held-out scan. The interior arm
  holds; the full-frame arm's disjoint construction is inconclusive because its
  cross-acquisition similarity contrast is close to noise (reliability 0.106), and the run
  says so rather than rounding it into a pass.
- **Survives the input pipeline.** Rebuilt from native voxels rather than JPEG slices, the
  interior arm is unchanged within noise and the full-frame arm attenuates by 0.08 to 0.11
  and stays clear of zero. The full-frame arm is not on a common intensity scale across
  acquisitions, so the interior arm is the one to trust.
- **Reproducible from an empty directory.** `code/regenerate.sh` downloaded all twelve discs,
  verified every hash against `inputs/disc_sha256.txt`, rebuilt the 633 feature files from
  native voxels, re-ran all four probes and matched all four outputs against
  `out/checksums.sha256` byte for byte. The log is `out/regeneration_test.log`.

## Two limits this run did not settle, kept rather than dropped

- **The export's per-acquisition intensity rule is not pinned.** It is per acquisition;
  whether it is maximum-to-255, a percentile window or a window-and-level is not established,
  because the one subject whose acquisitions differ enough to distinguish them (OAS1_0354) was
  processed and its disc dropped before its volumes were kept. `code/probe_rule_0354.py` is
  written and needs `keep0354/OAS1_0354_MR1/RAW` to run.
- **The export's provenance is unknown beyond one fact.** Its slices match the release's RAW
  volumes plane for plane, but the per-acquisition intensity scaling is not something the
  release contains, so the export passed through a conversion step whose code is not
  available. Any comparison between the two pipelines carries that limit.

Both are limits on what a comparison between the pipelines can mean, so neither can be
dropped from a README without making the comparison look stronger than it is.

## What is not here

Five files are withheld, and `out/checksums.sha256` ships unmodified so all thirty files in
the package are named even where they are absent:

- `inputs/manifest_routeA_162.csv`: the 162-person panel with a diagnosis on every row.
- `inputs/features_12cubed_routeA.npz`: the frozen feature array.
- `inputs/jpeg_sample_3subjects.tar.gz`: image slices from three subjects.
- `out/per_person_both.csv`, `out/per_person_raw.csv`: per-person tables carrying the label.

Two of the four outputs the regeneration check verifies are the per-person tables, so a
reader re-verifying inside this repository covers `results_raw.json` and `export_probe.json`;
the other two need the package.

## Running it

    bash experiments/12_routeA_predictive/raw_magnitude/code/regenerate.sh /path/to/workdir

Needs the twelve OASIS-1 release discs, about 18 GB, hash-pinned and fetched by the script,
and the panel table and feature array restored under `inputs/`. An OASIS account is required
for the discs; `docs/data-availability.md` has the request route and the hashes.
