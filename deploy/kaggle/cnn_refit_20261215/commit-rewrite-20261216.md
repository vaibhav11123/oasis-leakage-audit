# Commit hashes and the 2026-12-16 identity rewrite

The repository's commit identities were rewritten on 2026-12-16 so every commit is authored and committed
by Vaibhav Singh <vaibhav11123@users.noreply.github.com>. Only commit metadata changed: every commit tree
hash is identical before and after, so every file and every number in the records stands.

Two places still carry pre-rewrite hashes and cannot be fixed from here:

1. The Kaggle kernel versions already pushed embed the old strings in their own text. A reader who follows
   one of those strings will not find the commit by hash; the table below maps it to the current one. If a
   future version is pushed, fix the strings then.
2. The branch `prerewrite-20261216` on the remote is the pre-rewrite head of `main`, kept so the old
   history survives.

## Old to new, for every commit this repository cites

| old | new | cited in |
| --- | --- | --- |
| `7ce7b2555489b7c6f7bbdf436220199b617c871f` | `d9397544a515126e15b3af8cc39891de7461e95f` | `CHANGES.md`, `experiments/13_dallas_rerun/README.md`, `experiments/13_dallas_rerun/README_RUN.md` |
| `5f74c48565178a25218b89130adbe94d182b53a2` | `4967ce28ccf6c94acccebdf1ba8c1b544e1c2edc` | `CHANGES.md` |
| `afb43d2b1982fccc6646e1abd025b298ab5ac99f` | `ab1b6a28d97f1e832d13e59b116893f65c5e5f73` | `REPRODUCE.md` |
| `7ede4c7e45e17f15d4d1b58abc3d98a5f999e2f9` | `ae7c91fe28f243af6d7089ab8eb85a15be34c045` | `deploy/kaggle/cnn_refit_20261215/build_notebook.py`, `research/cnn_refit_20261215/kaggle_step_20261215/step_record.json` |
| `3331214f3da10ddb312475634b0403a76451f8a4` | `496daec6cef3efb2211cfc3a0c28f06a4a3e441d` | `deploy/kaggle/cnn_refit_20261215/dataset-metadata.json`, `deploy/kaggle/cnn_refit_20261215/push.md`, `deploy/kaggle/cnn_refit_20261215/spec.md` |
| `40007c6fe9525fe3cc741131cf49868468e857c2` | `13e1795fd4cf0a211f47bd96c86d30884a37aa76` | `docs/RUNS.md` |
| `d7a37729dbef2e2391d78e9374029c43684d1be0` | `9c4f9ba81b63d962fa2e043dd0dab67dbf63fd9e` | `docs/evaluation.md`, `docs/evidence.md`, `docs/image-analysis.md` … |
| `517909ceb071dcd8a61d5c650d1ab503f79b4cf5` | `f934beea548c0043d631d40e558a7282c5a2317f` | `docs/ledger.md`, `scripts/build_ledger.py` |
| `cd1ccd1e4ea4ec43a3e2b86642e0c08fcaf27685` | `62dcd7bea97fa4899c21eabd4362d67f963dd5cb` | `docs/ledger.md`, `scripts/build_ledger.py` |
| `543f28fab902b754065c0eb8542eb522005acfe3` | `2f14c5f20750a276a5a25db063c2f4563fb27eda` | `docs/ledger.md`, `scripts/build_ledger.py` |
| `b54ccd527794f7de3cc16a65b90b0f432b0711e8` | `f009596cf16d69804321818021cd69948d1ed683` | `docs/ledger.md`, `scripts/build_ledger.py` |
| `7bc5b7c976050ccfe74e39c887f90dc17111138d` | `4a7aab3560947c24a85c354cd708386e693d3abb` | `docs/ledger.md`, `docs/submission.md`, `scripts/build_ledger.py` |
| `02c509b6568a8ab86a6d632839b76e01da0a287a` | `7b095f509f350e2386097c6175fa90629ba37f9e` | `docs/recovery-20261215.md`, `research/cnn_arm_rerun_20261214/recovery_receipt.json`, `research/linear_arm_rerun_20261214/recovery_receipt.json` … |
| `1027a17251fc40efa06abbd3fceda0715a89890a` | `d3a7a821b44102148882c9ad7e0db380ae90f066` | `docs/verification-fresh-20261215.md` |
| `89b29ed2774ddca9ac09887102777ecaa8c8b21e` | `5f20af1d63b03886eefe07c281017f0c30506977` | `docs/verification-fresh-20261215.md` |
| `ca1feb4dde7bc43abcadc277e97218beaf9a0b86` | `a2bc2c3d8b11f9e9db4872785e792c818d477eea` | `docs/verification-fresh-20261215.md` |
| `9737dbaea945f1d98c3b2e5f928858f1cf2bf6a9` | `bb68a84bbd1ef483ea37921723e29f8d439c5539` | `patches/claim_rows.json` |
| `df10cc6801ad3c3da9e8cb622557a65acf60fe82` | `68035c75a8d5c42187b0abdd7ce792592ab301e7` | `research/cnn_arm_rerun_20261214/refit_receipt.json`, `research/cnn_refit_20261215/RECORD.json`, `research/cnn_refit_20261215/refit_receipt.json` |
| `1aa231d070204b412272888b6dd52b44472aa385` | `92e5dbb9e4cdd3ea593e0211ec8cb289844755d3` | `research/cnn_arm_rerun_20261214/refit_receipt.json`, `research/cnn_refit_20261215/RECORD.json`, `research/cnn_refit_20261215/refit_receipt.json` |
| `6f2d4368ca1c0012781c368251d6c64bc40bf994` | `35008c5f9d01fd0c5899f7fd54754a62e062fc11` | `research/cnn_arm_rerun_20261214/refit_receipt.json`, `research/cnn_refit_20261215/RECORD.json`, `research/cnn_refit_20261215/refit_receipt.json` |
| `1d206e7d303f9b7ec0afcd055f2306d87ce51e98` | `ed10ebcaaf696171a1f8663c3d7f653e30dc505f` | `research/cnn_refit_20261215/RECORD.json` |
| `9bdc283a3403f301e3e38e2defda78b6933f8513` | `738f2557d2c02ce6eed0d6d953ca82143ab8bae7` | `research/cnn_refit_20261215/RECORD.json` |
| `c26e4ee5b5dbf43f45e8eb6446fe963051e6be22` | `c2262fa2a26c06a11139401689756c8f63d3ed32` | `research/linear_converged_20261215/config.json` |

23 commits are cited across the tree. The rewrite changed all 413 commits on `main`; the full mapping
can be recomputed by matching tree hashes between `prerewrite-20261216` and `main`.
