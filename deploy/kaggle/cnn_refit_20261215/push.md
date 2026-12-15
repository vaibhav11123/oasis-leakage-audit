# Pushing and starting the refit

Verified 2026-12-15: the vault's Kaggle credential for this account authenticates as a **Bearer token**.
`Authorization: Basic <user:key>` returns 401 on `/api/v1/kernels/list`; `Authorization: Bearer <key>`
returns 200 and lists the account's kernels. The credential is read inside the command from its 0600
vault file and never printed.

## 1. The code dataset (private, 11 MB, no data)

    K=$(cat <vault path>/password)
    cd <dir holding repo/ and dataset-metadata.json>
    curl -s -H "Authorization: Bearer $K" -F "metadata=@dataset-metadata.json" \
         -F "file=@cnn_refit_code_3331214.tar.gz" \
         https://www.kaggle.com/api/v1/datasets/create

Dataset id `vaibhavsinghismysir/oasis-leakage-audit-code-3331214`, sha256 of the tarball
`713a82ea6a4075ae8f3775c4...`, 991 files under `repo/`, `RUN_MANIFEST.sha256` at the root of `repo/`.

## 2. The notebook version

    curl -s -H "Authorization: Bearer $K" -H "Content-Type: application/json" \
         -X POST --data @push.json https://www.kaggle.com/api/v1/kernels/push

`push.json` carries: slug `vaibhavsinghismysir/notebookab8fa5af0c`, `newTitle` unchanged, the notebook
source from `notebook.ipynb`, `isPrivate: true`, `enableGpu: true`, `enableInternet: false`, and two
dataset sources: the existing OASIS export dataset and `oasis-leakage-audit-code-3331214`.

## 3. Start and watch

The run takes roughly an hour on T4 x2, so it does not finish inside one session. Status:
`GET /api/v1/kernels/status?userName=...&kernelSlug=...`. A completed notebook is not evidence: the
bundle under `/kaggle/working/bundle` has to come back, hash-verify, and replay from an empty directory
before any number from it is quoted.
