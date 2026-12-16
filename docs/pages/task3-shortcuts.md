# Task 3: shortcuts, frozen border arms, and what stays separate

The brief asks what shortcuts or confounds a model might use. The strongest answer this
repository can give on an image-level border edit is the **frozen-model refit** in
[`research/border_refit_20261215`](../../research/border_refit_20261215/): four arms on one
protocol, with a self-paste edit control and donor border swaps.

Shell geometry and mask-only attribution are **different experiments**. They keep their own
pages and labels; they are not arms of the frozen four-arm figure.

## Frozen border refit (hero result)

![Frozen four-arm border refit: original, self-paste, same-class donor, opposite-class donor; unweighted AUROC from scores.json; RF01–RF04](../figures/fig_task3_frozen_four.png)

**Inspect.** Open
[`outputs/scores.json`](../../research/border_refit_20261215/outputs/scores.json),
[`outputs/protocol.json`](../../research/border_refit_20261215/outputs/protocol.json), and
[`outputs/replay_receipt.json`](../../research/border_refit_20261215/outputs/replay_receipt.json).

**Arms (exactly four):**

| Arm | Role | Unweighted AUROC | Claim |
| --- | --- | --- | --- |
| Original | Unedited | 0.7876 (written 0.788) | RF01 |
| Self-paste | Edit-operation control — does the paste itself change predictions? | 0.7876; Δ vs original **0.0** | RF02 |
| Same-class donor | Substituted border, same CDR class | 0.8807 (~0.881) | RF04 |
| Opposite-class donor | Substituted border, opposite class | 0.5819 (written 0.582) | RF03 |

Opposite-class versus original is the headline contrast: **0.788 → 0.582** (RF01 → RF03), with
paired contrast interval on `d_auroc` about −0.277 to −0.136. Quote the estimates; do not
sloganize the opposite-class arm as “below chance.”

Self-paste is bit-identical to original in this run: the edit path alone does not move AUROC.
Donor swaps move it — same-class up, opposite-class down — so the substituted border carries
class information under this frozen protocol.

**Verify (Replay).** Name the required private bundle under `~/oasis-audit-data/border_refit_20261215`
and the in-repo receipt. Inspecting `scores.json` is not the same as replaying the analysis.
See the probe [README](../../research/border_refit_20261215/README.md).

## Shell and mask (separate)

- **Shell / acquisition geometry:** [`border-shell.md`](border-shell.md) — its own question and
  evidence. Do not draw shell as a fifth frozen arm.
- **Mask-only control:** sealed MIXED result (own-minus-donor excludes zero in both fills; neither
  clears the random-mask floor). No heatmap attribution claim. Declared on Evidence / shelf, not
  as a Task 3 hero arm.

## Older region-only and intensity evidence (kept, not the lead)

Region-only fits (N45–N50) and frozen blackout/swap aggregates from the December delivery
(N51–N52) remain in the claim table as quoted/aggregate material. Intensity / blur controls
(V05, V06) remain the intensity row of the shortcut sheet. They do not replace the frozen
four-arm refit above.

The mask-and-crop *sheet* intervention against an arbitrary fitted CNN image pipeline is still
empty where no compositing artefact exists; that is separate from the border_refit arms, which
**did** run.

## Evidence

| what | where |
| --- | --- |
| Frozen four-arm AUROCs and contrasts | RF01–RF04 → `research/border_refit_20261215/outputs/scores.json` |
| Protocol / replay | `protocol.json`, `replay_receipt.json` |
| Hero canvas | `docs/figures/fig_task3_frozen_four.png` (script beside it) |
| Intensity control | V05, V06 |
| Shell page | [`border-shell.md`](border-shell.md) |
| Shortcut sheet canvas | `docs/figures/fig_shortcut_sheet.png` |
