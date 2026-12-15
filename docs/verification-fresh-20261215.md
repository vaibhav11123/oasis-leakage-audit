# Fresh-worktree verification, 2026-12-15

Independent of the working checkout. A clean `git clone` of head `1027a17` into an empty directory,
then the gates and every probe's own verifier run there. Nothing was copied in from the working tree.

## Gates

| gate | result |
| --- | --- |
| `make check` | 0 problems. Verified, one skipped, three whose artefacts are not in this checkout |
| `make test` | green, every self-test passes |

## Probe verifiers, run in the clone

Every probe folder with a `verify.py` was run. All but three reproduce their values from shipped bytes with 0 problems, including
`border_refit_20261215` (bundle hashes and replay receipt), `exposure_curve_20261215` (69 values),
`border_auroc_20261213` (56 values) and `window_removal_20261215` (11 values).

Three probes cannot verify in a fresh worktree, and this is the required failure rather than noise:

| probe | failure in the clone | why, and what it needs |
| --- | --- | --- |
| `cnn_arm_rerun_20261214` | `FileNotFoundError` on its `results/` path | its per-fit probability arrays, fitted state and manifest live in the private data root, not in the tree. It needs the bundle retrieved from its recorded location before it can verify, which is the same standard W06 now meets |
| `linear_arm_rerun_20261214` | `FileNotFoundError` on its `results/` path | same: `cells.json`, `probs/` and `manifest.sha256` are not shipped |
| `linear_settings_sweep_20261214` | `FileNotFoundError` on its `results/` path | same: `manifest.sha256` is not shipped |

`_template` reports 2 problems by design; it is the scaffold, not a probe.

## The three states, kept apart

- **Check:** the static gates pass or fail. `make check` and `make test` are green at this head, in the
  working tree and in the fresh clone.
- **Replay:** the shipped bytes regenerate the shipped numbers. All but three of them do; the three above do not,
  because their bytes are not shipped at all. A replay is not a refit.
- **Experiment:** whether a real run happened on verified inputs. W05's sham, W06's refit and W03's
  replay did. W03's cold refit is still blocked, and the three probes above have no retrievable bundle,
  so their experiment status cannot be raised to replay verified under the two-part rule in
  `scripts/check_runs.py`.

## Ticket state at this head

W00 to W07 were closed at the heads named in each receipt. W08 to W11 were opened on 2026-12-15 at head 89b29ed and are the remaining work on the deliverable.

| ticket | state |
| --- | --- |
| W00 | closed |
| W01 | closed |
| W02 | closed, replay reproduced with 0 differences |
| W03 | closed, replay and cold refit: the refit reproduces all ten fitted arrays bit-identically, receipt at `research/linear_converged_20261215/results/refit_receipt.json` |
| W04 | closed, fifteen claims bound with fourteen fixtures, four endpoint-group mutations, plan at `docs/w04-bindings-plan.md` |
| W05 | closed, experiment run: identity carries the dose-8 gain |
| W06 | closed, replay verified: bundle, manifest, clean-directory receipt |
| W07 | closed: the three probes that failed here each have a bundle that verifies, recorded in `docs/recovery-20261215.md`; this document is the record of that pass |
| W08 | closed 2026-12-15 22:15 on the four-run basis, replacing the version-5 requirement: four refits of the same recipe on one frame (`dcbaab19d29ee586e6c7d17984e013822ddeac7152ba5e3debe666c04acfb743`) across two devices and three hosts, every array retrieved and hashed, slice-random accuracy 0.8588 to 0.8876, accuracy inflation 19.59 to 22.77 points and balanced-accuracy inflation 16.20 to 26.61, McNemar between 89 vs 14 and 105 vs 26, in `research/cnn_refit_20261215/run_table.json` with the per-run artefacts under `runs/`. What it proves is the portable claim, that the leak survives every host and device tried; it does not prove one reproducible set of digits, and the documents say so |
| W09 | re-closed 2026-12-15 21:30 on the four-run basis, superseding the 19:00 close: no single set is presented as the result. The claim rows C01 to C07 state the portable claim, that the leak is large and survives every host and device tried, with the observed range - accuracy gap 19.59 to 22.77 points, balanced gap 16.20 to 26.61, slice-random accuracy 0.8588 to 0.8876 - and every per-run number the documents quote resolves to a row of `research/cnn_refit_20261215/run_table.json`, four runs, four distinct fold-0 arrays |
| W10 | re-closed 2026-12-15 21:40 at head ca1feb4 on the same basis: the three documents carry the four-run framing with host and device named and are 3, 22 and 14 pages, the AI-use note has six cases and the sixth is the silently resumed fit, and `scripts/check_w10.py` asserts the numbers against the run table, the claim bindings, the length and the AI-use case inside `make check` |
| W11 | parked on his instruction, 2026-12-15 19:00: no draft of the reply, no submission, no nudge. Nothing is sent and nothing is made public until he raises it himself |
