# anatomy_afids_20261213

The AFIDs anatomy run of 2026-12-13, migrated out of a conversation and into the tree.

**Citations.** The protocol is Lau JC, Parrent AG, Demarco J, Gupta G, Kai J, Stanley OW,
Kuehn T, Park PJ, Ferko K, Khan AR, Peters TM, *A framework for evaluating correspondence
between brain images using anatomical fiducials*, *Human Brain Mapping* 2019;40(14):4163-4179,
doi:10.1002/hbm.24693. The annotation release is Lau JC et al., Open Access Series of Imaging
Studies (AFIDs-OASIS), version 1.0.1, Zenodo, doi:10.5281/zenodo.7641090, fetched from
`github.com/afids/AFIDs-OASIS` at commit `85b1aad`; its data descriptor is Taha A et al.,
*bioRxiv* 2022.11.21.516173. The imaging data behind the annotations is OASIS-1 (Marcus et al.
2007, doi:10.1162/jocn.2007.19.9.1498) and stays under the OASIS-1 data use agreement; the
release's own imaging and derivatives agreements govern the 138 annotation files; the
derivatives agreement is CC BY 4.0. The files are not redistributed here: `afids_release/
SHA256SUMS` holds their per-file hashes and `verify.py` fetches and checks them. `CREDITS.md`
has the terms in full.

## What was delivered

Four files, attached to the delivery rather than packed in an archive, so there is no tarball
and the registry row's archive column reads `none`. Each one is pinned by sha256 in
`config.json` and re-checked by `verify.py`:

| file | rows | what it is |
| --- | --- | --- |
| `delivered/afids_overlap.csv` | 30 | the AFIDs-OASIS30 subjects, which of them are in the Kaggle export, and the export label and MMSE |
| `delivered/afids_landmark_spread.csv` | 32 | per landmark, over the 27 annotated subjects: mean and SD of the superior-inferior offset from the anterior commissure, and the interrater median and 90th percentile |
| `delivered/head_placement_shift.csv` | 327 | per subject, the head's displacement in slice indices within the stored axis |
| `delivered/fig_mapping_spread.png` | | the page's figure: the placement histogram over the 327, and the eight ventricular landmarks over the 27 |

`run.py` recomputes every number the page takes from these files and writes
`outputs/anatomy_summary.json`; `verify.py` checks that summary against the 34 values the spec
declares and against the pins. It needs no data root: the delivered outputs are its only
inputs.

## Where it came from

The run was made on 2026-12-13 while the task 2 anatomy page was being written, and its
outputs were delivered to the person who asked for the page. It arrived with no spec, no code,
no seed and no parameter file, which is why `config.json` records `reconstructed-after-run`:
the spec describes what the outputs show the run did, and the parameters it carries are the
ones the page's arithmetic needs, each with a note saying where it came from.

## What it carries, and what it does not

Seven claim rows reproduce in full from the delivery and now name it:
**P23, P26, P28, P31, P33, P36, P38**.

Eleven rows from the same run stay `unverified`, each with its reason in the row and in the
spec's Notes: P20, P21, P29, P34, P35 need the gated native volumes; P22 needs the per-pair
rater disagreement; P24 and P25 need the 138 released annotation files; P27 needs the full
three-dimensional AC-PC distance; P32's second clause needs the mean head centre; P37 is
contradicted by the delivery.

## Two defects this migration found

Neither changes a delivered number. Both are for the page's owner to decide.

1. **P28's percentages are not what its sentence says.** 58 and 26 per cent are the share of
   subjects 9 and 18 or more indices from zero, which is what the figure's own box says.
   Recomputed from the cohort mean placement, as P28's wording has it, the shares are 56.27 and
   21.71 per cent. The numbers stay; the sentence should say "from zero" or carry the other
   pair.
2. **P37's "none of them annotated" is false.** Five of the 27 annotated subjects,
   OAS1_0101, OAS1_0117, OAS1_0145, OAS1_0239 and OAS1_0249, are among the 20 without a
   complete 61-slice mpr-1 series. P33's own text says 22 of the 27 have a complete series, so
   the two rows disagree and P33 is the one the placement file supports. The row stays
   unverified; the 20 itself reproduces.

## What it cannot claim

That the run would produce these files again. There is no code and no seed, the images behind
the placement measure are gated, and the profile-alignment method is one sentence on the page.
What a reader can do is check every number the page quotes against the files the run delivered,
which is what `make probe-verify NAME=anatomy_afids_20261213` does.
