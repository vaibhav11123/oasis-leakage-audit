# afids_release

`SHA256SUMS` is the per-file manifest of the AFIDs-OASIS annotation release: 138 `.fcsv`
ground-truth and rater files. **The files themselves are not in this repository.** They are
fetched and checked at verify time.

- Release: Lau JC, Parrent AG, Demarco J, Gupta G, Kai J, Stanley OW, Kuehn T, Park PJ,
  Ferko K, Khan AR. Open Access Series of Imaging Studies (AFIDs-OASIS), version 1.0.1
  [computer software]. Zenodo, 14 February 2023. doi:10.5281/zenodo.7641090
- Repository: https://github.com/afids/AFIDs-OASIS, at HEAD `85b1aad` when fetched on
  2026-12-13. An earlier version of this probe recorded `85b1aab`, which is not an object in
  that repository; the files match HEAD, so that id was a transcription error.
- Citation: Lau et al. 2019 and Taha et al. 2022 for the release, Marcus et al. 2007
  (doi:10.1162/jocn.2007.19.9.1498) for the imaging data behind the annotations. `CREDITS.md` at
  the repository root has both.

To fetch by hand:

    git clone https://github.com/afids/AFIDs-OASIS /tmp/afids-oasis
    cd /tmp/afids-oasis && sha256sum -c /path/to/this/folder/SHA256SUMS

`make check` runs the same check: if the files are present under `derivatives/` they are
verified in place, and if they are absent the probe clones the release into a temporary
directory, checks all 138 hashes, and reports a skip rather than a failure when there is no
network.
