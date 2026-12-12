# 19 ON-Harmony: vendor change against scanner change

**Paper:** none yet. No row in `claim_table.csv` carries these numbers, and none is quoted in the
write-up as it stands.

A re-cut of the identity arm in `17_onharmony_cross_scanner`, on that run's own per-query
predictions. One reference scanner, one fixed gallery of 20 images, and the same person's query
scored twice: from another scanner of the same vendor, and from a scanner of a different vendor.
The interval is paired by person because the two queries are the same people.

It answers a different question from both directories it sits between. `08_onharmony` reports the
four-shared-scanner arm as one mean over all twelve ordered pairs; `17` adds the pair-level cosine
readout. Neither separates a vendor change from a scanner change, and that is what this does.

## The scanners, and why vendor is not isolated

| scanner | vendor | model | site |
| --- | --- | --- | --- |
| NOT1ACH | Philips | Achieva | Nottingham |
| NOT2ING | Philips | Ingenia | Nottingham |
| OXF1PRI | Siemens | Prisma | Oxford |
| OXF2PRI | Siemens | Prisma | Oxford |

The Nottingham pair is the same vendor and a **different model**, Achieva against Ingenia. The
Oxford pair is the same vendor and the **same model**, Prisma against Prisma, differing in site
only. So the same-vendor arm holds the vendor fixed and lets model or site vary, and the
different-vendor arm varies the vendor as well. That is why the eight triples do not agree in
size, +35 to +70 points, and the table is reported in full rather than as a single mean.

The nine-person same-scanner comparison in `17_onharmony_cross_scanner` stands as its own separate
result. It is not superseded by this and it is not pooled with it.

## Results

20 people, gallery of 20 images, chance 0.05, person-paired bootstrap over people, 10,000 draws,
seed 7, the frozen `analysis.py`'s own `boot_paired`.

| reference | same vendor | different vendor | rate same | rate diff | both | same only | diff only | neither | gap, points [95%] |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| NOT1ACH | NOT2ING | OXF1PRI | 0.950 | 0.300 | 5 | 14 | 1 | 0 | +65.0 [+40.0, +90.0] |
| NOT1ACH | NOT2ING | OXF2PRI | 0.950 | 0.250 | 5 | 14 | 0 | 1 | +70.0 [+50.0, +90.0] |
| NOT2ING | NOT1ACH | OXF1PRI | 0.950 | 0.250 | 5 | 14 | 0 | 1 | +70.0 [+50.0, +90.0] |
| NOT2ING | NOT1ACH | OXF2PRI | 0.950 | 0.250 | 5 | 14 | 0 | 1 | +70.0 [+50.0, +90.0] |
| OXF1PRI | OXF2PRI | NOT1ACH | 0.900 | 0.550 | 11 | 7 | 0 | 2 | +35.0 [+15.0, +55.0] |
| OXF1PRI | OXF2PRI | NOT2ING | 0.900 | 0.350 | 7 | 11 | 0 | 2 | +55.0 [+35.0, +75.0] |
| OXF2PRI | OXF1PRI | NOT1ACH | 0.800 | 0.450 | 7 | 9 | 2 | 2 | +35.0 [+5.0, +65.0] |
| OXF2PRI | OXF1PRI | NOT2ING | 0.800 | 0.350 | 6 | 10 | 1 | 3 | +45.0 [+20.0, +70.0] |

Mean across the eight: same-vendor 0.900, different-vendor 0.344, gap +55.6 points, positive in
8 of 8, and every interval excludes zero, the weakest lower bound +5.0.

## What the input is, and where it is held

`predictions.csv` from the `17` run, one row per arm, gallery scanner, query scanner and person.
It is held in the run archive rather than shipped, as it is a per-subject prediction file: its
sha256 there is `1e0e69c1953a415fa1f3ea2c3346d85362a70c68500dae87d6cfad0d93343669`, and the run
verified that hash before this script ran.

## Regenerate

    python3 recut.py --predictions /path/to/predictions.csv

writes `results.json` and prints the table above.
