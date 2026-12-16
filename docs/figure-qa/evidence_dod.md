# Definition of Done — industry evidence pack

## Exits

| Command | Exit | Note |
| --- | --- | --- |
| `PATH=.venv/bin:$PATH make check` | 0 | After checksum + ledger refresh |
| `PATH=.venv/bin:$PATH make test` | 0 | |
| `PATH=.venv/bin:$PATH python3 scripts/check_w10.py` | 0 | length = 3 pages |
| `make docs/build/submission-rebuilt.pdf` | 0 | wkhtml pipeline |

## Deliverables

| Item | Path |
| --- | --- |
| Submission PDF | `docs/submission.pdf` (copied from `docs/build/submission-rebuilt.pdf`) |
| Page proofs | agent Read of `/tmp/sub_page-1.png` … `-3.png` |
| Scorecard | `docs/figure-qa/scorecard_3pp.md` |
| Disposition | `docs/figure-qa/disposition.md` |
| Web refs log | `docs/figure-qa/web_refs_applied.md` |
| Tip verify notes | `docs/_factory_verify_128907d.md` |

## Changed surfaces (explicit; do not `git add -A`)

- `docs/submission.md`, `docs/submission.pdf` (3 pages; wkhtml)
- `docs/ai-use.md` (wrong-arm lead)
- `CITATION.cff` (author email)
- `README.md` (AI lead; de-name)
- `CREDITS.md`, `AGENTS.md`, `docs/RUNS.md`, `research/REGISTRY.md`, `research/oasis_starter_notebook_20261212/spec.md`
- `claims/claim_table.csv` (N01 note de-name) → `docs/claims.md` regenerated
- `docs/ledger.md`, `runs/checksums.sha256`
- `docs/figure-qa/*`, `docs/_factory_verify_128907d.md` (new)
- `docs/build/submission-*` (local build; may be gitignored)

**Assigner personal name:** zero matches in `*.{md,csv,cff,txt,py}` after sweep.

## Tectonic

**Not done** — first candidate stays on `make paper` / wkhtml / `docs/submission.md` as planned.

## STOP

Owner decision: commit / push. Agent does not commit unless asked.
