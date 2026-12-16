# Tip verify at 128907d — factory close-out

**HEAD:** `128907d` (baseline tip).  
**Runner:** `PATH=.venv/bin:$PATH python docs/figure-qa/factory_28.py --root .`

## Gaps closed this pass

| Gap | Resolution |
| --- | --- |
| `fig_pos_curve` / `fig_pos_drift` (X08/X09) | Generator was always at `experiments/16_cnn_reconstruction_sweep/code/fig_pos.py`. CSV is at `experiments/16_cnn_reconstruction_sweep/results/position_curve.csv` (32 rows). Script now points there; sweep `style.py` is print B&W. Regenerated. |
| `fig_exposure_curve` (R10) | Regenerated from `research/exposure_curve_20261215/fig.py` (not the sham). Dual series: linestyle + marker + hatch. |
| 28-ID factory | `docs/figure-qa/factory_28.py` walks all 28 IDs + 4 prompt-inventory rows; writes `manifest.json`, `scorecards/<ID>.md`, `disposition.md`. |

## Manifest counts

See `docs/figure-qa/disposition.md`: REDESIGNED 3 (R10, X08, X09); SHIP 4; LINK 1; RETAIN 4; VERIFIED 16; blocked 0. Prompt rows: P_EXECUTE, P_RESUME, P_VISUAL_QA, P_FINAL_REVIEW.

## Gate

```bash
PATH=.venv/bin:$PATH make check
PATH=.venv/bin:$PATH make test
PATH=.venv/bin:$PATH make paper   # force after figure swaps
# submission Pages == 3
```

**STOP for owner commit** — no push from the agent.
