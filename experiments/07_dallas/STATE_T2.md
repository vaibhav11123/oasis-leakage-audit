# T2 arms — state: COMPLETE

Spec frozen and hashed 2026-12-12T06:24:26 IST (SPEC_T2.md, sha256 21af4760...), before any T2 number.
T1 protocol complete and untouched (SPEC.md, README.md). No T1 number recomputed, restated or adjusted.

Done, in order:
06:24  SPEC_T2.md written and hashed
06:25  248 T2w files downloaded (162 wave 1, 86 wave 3, 2.34 GB)
06:34  extract1_t2.py 248/248 blocks; extract2_t2.py 248/248 refined, template_t2.npy
06:35  manifest_t2.csv + QC gate: 162 wave1, 86 wave3, zero failures
       (nonzero frac 0.452-0.573; NCC 0.741-0.987 median 0.900; 4 NCC values recomputed
        directly because the killed run did not flush its qc log line)
06:36  prep_t2.py: T1 transform replayed and verified against frozen Z (max diff 2.4e-6);
       arm 2 feature spaces (2P, 2S); arm 1 space at 85 components
06:36  ARM 2: rank-1 2P 10/162 = 0.0617 [0.030,0.111]; 2S 9/162 = 0.0556 [0.026,0.103]
06:37  ARM 1: rank-1 35/86 = 0.4070 [0.302,0.518], chance 0.0116
06:38  matched86.json: T1 restricted to the same 86 people, 4y 0.4070, 8y 0.3372
06:38  README_T2.md, checksums (55 files, verified), tar delivered
06:39  scanner-change fact verified from the paper and added to both READMEs

Nothing outstanding. Remaining optional work, not started and not needed for the report:
a T1-versus-T2 arm at wave 3, or a T1 arm restricted to the 86 with matched component count.
