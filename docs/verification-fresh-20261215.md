# Fresh-worktree verification, 2026-12-15

Independent of the working checkout. A clean `git clone` of head `d3a7a82` into an empty directory,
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

| ticket | state |
| --- | --- |
| W00 | closed |
| W01 | closed |
| W02 | closed, replay reproduced with 0 differences |
| W03 | closed for replay; cold refit blocked and recorded |
| W04 | closed for seven bound claims; routed attribution, border, wrong-label replay and exposure endpoints still unbound |
| W05 | closed, experiment run: identity carries the dose-8 gain |
| W06 | closed, replay verified: bundle, manifest, clean-directory receipt |
| W07 | this document |
