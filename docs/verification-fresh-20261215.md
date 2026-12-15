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
| W08 | open: Kaggle version 5 of `notebookab8fa5af0c` runs end to end and its bundle is retrieved and hash-verified against the local refit. Closes when the version's own `/kaggle/working/bundle` comes back, every hash verifies against its `manifest.json`, and its ten arrays are compared with `~/oasis-audit-data/probe_bundles_20261215/cnn_refit_20261215`. Owned by this task; it waits on Kaggle's queue, not on him |
| W09 | open: the number-set decision, which set the claim rows C01 to C07 and the write-up carry, and the reconciliation of the other set to it so the repository holds one answer. Closes when the rows and `docs/writeup.pdf` carry one set and the other is recorded as a stated disagreement with its cause. Owned by this task; **it waits on him**, because choosing between two deterministic sets from two machines is his call |
| W10 | open: the 2 to 3 page write-up, including the AI-use note that names a real case where the tool was wrong. Closes when the pages carry the chosen numbers, the note, and Dr Bhat's sentence on page 1. Owned by this task; **it waits on him** for the W09 decision before the numbers go in |
| W11 | open: the reply to Dr Bhat and the repository visibility question. Closes when he gives the words of the reply and the visibility he wants; nothing is sent and nothing is made public before that. **It waits on him** on both counts |
