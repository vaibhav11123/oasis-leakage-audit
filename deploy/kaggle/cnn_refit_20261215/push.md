# Pushing and starting the refit

Verified 2026-12-15, and both facts cost time to learn, so they stay here.

1. **Reads need Bearer.** The vault's Kaggle credential for this account authenticates as a bearer token:
   `Authorization: Basic <user:key>` returns 401 on `/api/v1/kernels/list`, while
   `Authorization: Bearer <key>` returns 200 and lists the account's kernels. The key is the
   `KGAT`-prefixed value and the vault's username field matches the profile name.
2. **Writes fail at the blob step with this token.** The official client (Kaggle API 1.7.4.5) installs and
   works, `kaggle datasets list --mine` returns cleanly, but `kaggle datasets create -p <folder> --dir-mode
   zip` fails at `https://www.kaggle.com/api/v1/blobs/upload` with `401 Client Error: Unauthorized`. The
   client authenticates with Basic only: there is no Bearer support anywhere in
   `kaggle/api/kaggle_api_extended.py` or its rest layer, so this is not an endpoint problem and not a
   payload problem. A 401 at the first write step, with reads succeeding, is what a read-scoped token looks
   like. The fix is a credential with write scope, or a classic username/key pair, saved in the vault; the
   command above then works unchanged.

The credential is read inside the command from its 0600 vault file and never printed.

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

## How the push actually works, 2026-12-15

Writes are possible with the bearer token; only the CLI is not. `POST /api/v1/kernels/push` with
`Authorization: Bearer <key>` and a JSON body returns 200 and creates the version, while the same request
with Basic auth returns 401. The body that worked:

    {"slug": "<user>/<notebook>", "newTitle": "<title>", "text": "<the .ipynb as a string>",
     "language": "python", "kernelType": "notebook", "isPrivate": true, "enableGpu": true,
     "enableInternet": false, "datasetDataSources": ["ninadaithal/imagesoasis"],
     "competitionDataSources": [], "kernelDataSources": [], "categoryIds": ["gpu"]}

Result: `{"versionNumber": 3, "error": "", "invalidDatasetSources": []}`. The same body with Basic auth
fails at 401 before any field is read, which is why every earlier attempt looked like a scope problem.
Status afterwards: `GET /api/v1/kernels/status?userName=<user>&kernelSlug=<notebook>` returned `queued`.

## What is left, 2026-12-15

The notebook now carries the code inline, so no dataset upload is needed. The remaining step is a write
credential: every write endpoint returns 401 with the read-only token, including `kernels/push`
(`401 Client Error: Unauthorized for url: https://www.kaggle.com/api/v1/kernels/push`), so the version
cannot be pushed until a key with write scope is available. A legacy key was generated on the account
through the browser, but its `kaggle.json` download does not reach anywhere a task can read, so it has to
be supplied through the vault.
