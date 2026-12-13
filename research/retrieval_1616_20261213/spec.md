# Probe: retrieval_1616_20261213

Status: reconstructed after the run. The instrument is not this repository's: it is the requester's
own check, run as written on the hash-verified export, and it supersedes any instrument of mine on
this question.

## 1. Question

Does the historical near-perfect within-series retrieval rate reproduce, and what does it depend on?

## 2. Instrument

His script, `FAU_OASIS_Export_Retrieval_Check.py`, unmodified. Per subject the gallery series is the
numeric minimum of (visit, mpr series), ordered by numeric stored slice index; pixels are Pillow
grayscale BOX resized to 16x16, 256 raw uint8 values; distances are squared Euclidean in float64;
a hit requires the best own-person distance to be strictly below the best rival distance, so an
exact tie is not a hit. The export must hash to
`441c77909d9d6c791bd9e7098786f0dcdac8a744498727763e1c3ecec5c9b3d0`, which the script asserts.

## 3. Result

Self only excluded: 21,165 of 21,167, with zero identity ties. Self and the subject's own
immediately adjacent stored positions excluded: 21,154. Different series from the same visit at
matched stored index: 20,878. Ties are zero in all three.

## 4. Fingerprints

The selection and the decode were checked against his two hashes rather than eyeballed, and both
match: ordered full ZIP member paths in UTF-8, one per image with a final newline,
`de596a5f2fb0eabd9d42e731c8388c2b1aba793e66d6e1df90a5667ecc8df99b`; pixel bytes, same row order,
raw row-major uint8, `28f3950d317d37be74094736c8c9574dca5a5db8d4d884c47385d80b7539e688`.

## 5. What this closes, and what it does not

It closes the question of whether the historical rate reproduces under his instrument: it does,
exactly. It does not recover the original run's inputs. Query IDs, gallery membership as stored,
neighbour indices, the 258-feature matrix and any PCA configuration are all missing from the tree;
the matrix did not survive a box rebuild. So the historical row is closed with those artefacts
named as missing, and the reproduced three rows stand as their own result.

## 6. Declared values

| value | declared | file |
| --- | --- | --- |
| `self_only_excluded` | 21165 | `outputs/his_script_results.json` |
| `self_and_own_immediate_positions_excluded` | 21154 | `outputs/his_script_results.json` |
| `different_series_same_visit_matched_index_hits` | 20878 | `outputs/his_script_results.json` |
| `within_series_queries` | 21167 | `outputs/his_script_results.json` |
