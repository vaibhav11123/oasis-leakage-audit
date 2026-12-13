# Probe: anatomy_afids_20261213

Written 2026-12-13, after the run. Status: reconstructed-after-run. The run was made on
2026-12-13 and delivered three CSVs and one figure with no spec, no code, no seed and no
parameter file, so sections 1 to 5 describe what its outputs show it did. What is pinned is
the delivery, not the method: see Notes.

## 1. Question

Do the numbers on `docs/pages/task2-anatomical.md` that come from the AFIDs anatomy run of
2026-12-13 reproduce from the four files that run delivered, and which of the claim rows P20
to P38 does that delivery actually carry?

## 2. Eligible population

- The 30 AFIDs-OASIS30 subjects in `delivered/afids_overlap.csv`, 27 of them in the Kaggle
  export. The three absent from the export are out of every landmark count.
- The 27 annotated subjects in the export, 32 landmarks each, in
  `delivered/afids_landmark_spread.csv`. Out: the 23 released annotation files that are not
  in their subject's ground-truth frame, which the run excluded from the disagreement count.
- The 327 subjects with a complete 61-slice mpr-1 series in
  `delivered/head_placement_shift.csv`. Out: 20 of the export's 347 subjects, and 5 of the 27
  annotated ones are among those 20.
- The 38 subjects with both the export and a native volume, and the six subjects used for the
  index comparison, are named on the page but are in no delivered file. Nothing here can
  carry them.

## 3. Statistic

- Head placement: the shift in slice indices per subject, then its standard deviation
  (sample, n-1), its full range, and the share of subjects at least 9 and at least 18 indices
  from zero. The mean-centred shares are computed beside them, because the two definitions
  differ and the page's wording names the second.
- Landmarks: per-landmark mean and SD of the superior-inferior offset from the anterior
  commissure, in millimetres, and the per-landmark interrater median and 90th percentile.
  The page's structure groups are the figure's: commissures are afid 1 and 2, frontal horn
  the two LV-at-AC landmarks (15, 16), temporal horn the four AL and AM ones (21 to 26),
  indusium griseum the two origins (27, 28).
- Bands: 18 indices divided by the placement SD; the placement SD divided by 8 indices; the
  quadrature sum of the placement SD and the ventricular landmark SD.
- Overlap and cohort arithmetic: counts, not estimates.

No interval is computed here. Every number is a deterministic function of the three CSVs.

## 4. Decision rule

A declared value is carried when it reproduces at the precision the page writes it. A claim
row is repointed from `unverified` only when every clause of its estimate reproduces from a
delivered file; a row with one clause that does not stays unverified and says which clause
failed.

## 5. What would falsify it

- The placement SD recomputing to anything that does not round to 14.4, or the range to
  anything but 66.
- The 58 and 26 per cent shares reproducing only when centred on the mean. They do not: they
  are displacement from zero, and the mean-centred shares are 56.27 and 21.71. If that
  reverses, the page's wording is the correct one and this probe's note is wrong.
- Any annotated subject appearing in the placement file who is not counted as having a
  complete series, which would repair P37's "none of them annotated" clause instead of
  breaking it.

## 6. Declared values

| value | declared | file |
| --- | --- | --- |
| `placement.subjects` | 327 | `outputs/anatomy_summary.json` |
| `placement.sd_indices` | 14.4 | `outputs/anatomy_summary.json` |
| `placement.range_indices` | 66 | `outputs/anatomy_summary.json` |
| `placement.share_ge9_indices` | 58 | `outputs/anatomy_summary.json` |
| `placement.share_ge18_indices` | 26 | `outputs/anatomy_summary.json` |
| `placement.annotated_with_series` | 22 | `outputs/anatomy_summary.json` |
| `placement.annotated_sd` | 14.5 | `outputs/anatomy_summary.json` |
| `placement.other_sd` | 14.3 | `outputs/anatomy_summary.json` |
| `placement.annotated_mean_below_other` | 5 | `outputs/anatomy_summary.json` |
| `landmark.subjects` | 27 | `outputs/anatomy_summary.json` |
| `landmark.lv_ac_r_mean` | 25.6 | `outputs/anatomy_summary.json` |
| `landmark.lv_ac_r_sd` | 3.2 | `outputs/anatomy_summary.json` |
| `landmark.lv_ac_l_mean` | 26.1 | `outputs/anatomy_summary.json` |
| `landmark.lv_ac_l_sd` | 2.8 | `outputs/anatomy_summary.json` |
| `landmark.temporal_sd_min` | 2.4 | `outputs/anatomy_summary.json` |
| `landmark.temporal_sd_max` | 3.2 | `outputs/anatomy_summary.json` |
| `landmark.interrater.commissures` | 0.32 | `outputs/anatomy_summary.json` |
| `landmark.interrater.frontal_horn_min` | 0.72 | `outputs/anatomy_summary.json` |
| `landmark.interrater.frontal_horn_max` | 0.76 | `outputs/anatomy_summary.json` |
| `landmark.interrater.temporal_min` | 0.7 | `outputs/anatomy_summary.json` |
| `landmark.interrater.temporal_max` | 1.2 | `outputs/anatomy_summary.json` |
| `landmark.interrater.indusium_min` | 1.4 | `outputs/anatomy_summary.json` |
| `landmark.interrater.indusium_max` | 1.6 | `outputs/anatomy_summary.json` |
| `bands.band_18_in_sd` | 1.25 | `outputs/anatomy_summary.json` |
| `bands.sd_in_8_index_bands` | 1.8 | `outputs/anatomy_summary.json` |
| `bands.quadrature_sd` | 14.7 | `outputs/anatomy_summary.json` |
| `quoted_p19.sd_low` | 2.1 | `outputs/anatomy_summary.json` |
| `quoted_p19.sd_high` | 2.4 | `outputs/anatomy_summary.json` |
| `overlap.in_export` | 27 | `outputs/anatomy_summary.json` |
| `overlap.absent` | 3 | `outputs/anatomy_summary.json` |
| `overlap.very_mild_in_export` | 1 | `outputs/anatomy_summary.json` |
| `overlap.mmse_30_all` | 30 | `outputs/anatomy_summary.json` |
| `series.incomplete_series` | 20 | `outputs/anatomy_summary.json` |
| `series.annotated_incomplete` | 5 | `outputs/anatomy_summary.json` |
| `all_30_3d.mean_mm` | 26.396 | `outputs/acpc.json` |
| `all_30_3d.sd_mm` | 1.408 | `outputs/acpc.json` |
| `all_30_3d.n` | 30 | `outputs/acpc.json` |
| `in_export_27_3d.mean_mm` | 26.238 | `outputs/acpc.json` |
| `in_export_27_3d.sd_mm` | 1.339 | `outputs/acpc.json` |
| `in_export_27_axial.mean_mm` | 25.586 | `outputs/acpc.json` |

## Notes

**What the delivery carries, and what it does not.** Seven claim rows reproduce in full from
these four files: P23, P26, P28, P31, P33, P36 and P38. Eleven do not, and they are not
promoted. P20, P21, P29, P34 and P35 need the native OASIS-1 volumes, which are gated and were
never delivered. P22 needs the per-pair rater disagreement the run computed over 85 pairs; the
delivered spread file carries only the per-landmark summary of it. P24 and P25 need the 138
released annotation files. P27's AC-PC distance is a three-dimensional quantity and the
delivered file carries only its superior-inferior component, PC at minus 2.6 mm from AC. P32's
standard error reproduces, 0.7955, but the clause "index 132 sits 3.5 indices above the mean
head centre" needs the mean head centre, which is in no delivered file. P37 is contradicted,
not missing: see below.

**P28's percentages are displacement from zero, not from the mean.** The page and the figure
both say 58 per cent 9 or more indices from the cohort mean placement and 26 per cent 18 or
more. Recomputed from the 327-row placement file, displacement from zero gives 58.41 and 26.30
per cent, which is what the numbers are; displacement from the mean gives 56.27 and 21.71. The
numbers are left exactly as delivered. The wording is recorded here as a defect for the page's
owner, because a reader who recomputes the sentence as written gets a different pair.

**P37 is contradicted by the delivery.** It says 20 subjects lack a complete 61-slice mpr-1
series and none of them is annotated. The 20 reproduces, 347 minus the 327 rows. The second
clause does not: five of the 27 annotated subjects, OAS1_0101, OAS1_0117, OAS1_0145, OAS1_0239
and OAS1_0249, are absent from the placement file, which is why P33's own text says 22 of the
27 have a complete series. Five of the twenty are therefore annotated. The row stays unverified
and its number is unchanged; the contradiction is reported rather than resolved here.

**What this probe cannot claim.** That the run would produce these files again. It has no code
and no seed, the images behind the placement measure are gated, and the profile-alignment
method is described on the page in one sentence. A reader can check every number the page
quotes against the files the run delivered; a reader cannot rerun the run.
