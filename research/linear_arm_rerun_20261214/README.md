# linear_arm_rerun_20261214

Scaffolded from `research/_template/` on 2026-12-14. Nothing has run yet.

## Fill in, in this order

1. **`spec.md`**, sections 1 to 5, before the run. Question, eligible population, statistic,
   decision rule, falsifier. These are what a later reader needs to have been fixed in
   advance, and they are the part no verifier can check for you.
2. **`config.json`**: the seeds and every parameter, the input hashes, and the outputs the
   run will write. `run_date` stays empty until it has run.
3. **`research/REGISTRY.md`**: add the row now, not after. `make check` refuses a probe
   folder it cannot account for, and the row is where the question and the verdict live.
4. **`run.py`**: replace the stub with the run. It reads config.json, writes only the
   declared outputs, and is deterministic.
5. **Run it**, then record the values in `spec.md` section 6 and set `run_date`.
6. **`make probe-verify NAME=linear_arm_rerun_20261214`**. It must pass before the probe is cited anywhere.

## Then

Say here what was delivered, where the archive is and its sha256, and what the run cannot
claim. A probe whose README does not say what it cannot claim is not finished.
