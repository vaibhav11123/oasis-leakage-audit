# retrieval_1616_20261213

The historical within-series retrieval rate, reproduced under the requester's own instrument on the
hash-verified export.

| row | hits | of |
| --- | --- | --- |
| self only excluded | 21,165 | 21,167 |
| self and the subject's own adjacent positions excluded | 21,154 | 21,167 |
| different series, same visit, matched stored index | 20,878 | 21,167 |

Zero identity ties in all three. Selection and decode were checked against the requester's two
hashes and both match, so the numbers are comparable rather than merely similar.

Run: the requester's `FAU_OASIS_Export_Retrieval_Check.py`, unmodified, against the export whose
sha256 it asserts. On a Python older than 3.11 it needs `hashlib.file_digest`, which the run
supplies through runpy rather than by editing the script.

Query IDs, stored gallery membership, neighbour indices, the 258-feature matrix and any PCA
configuration are all missing from the tree; the matrix did not survive a box rebuild. None of them
is needed to reproduce the three rates, and all of them are named here because they are what a
re-reading of the original run would have required.
