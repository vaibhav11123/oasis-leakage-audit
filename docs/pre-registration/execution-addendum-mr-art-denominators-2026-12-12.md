SHA-256 (body): f68e68a189c78de3919b67a93674a983046db9bbb8c21fefa9140ce30626b1c6
# Second execution addendum: MR-ART denominators, the code deviation, and a defect in the graded rule

## 1. What this is and is not

This fills the two fields the first addendum left open and corrects a defect in the decision rule that only became visible once the denominators were known. It edits neither the sealed pre-registration nor the first addendum. It does not report a framing result.

## 2. The deviation, verbatim

The frozen registration's template reference set, changed in one line. The wrapper prints this diff and refuses to run unless the diff is exactly this pair, in each direction:

```
--- register3_resumable.py
+++ build/register3_mrart.py
@@ -45,7 +45,7 @@
 keys = sorted(os.path.basename(f)[:-4] for f in glob.glob(_os.path.join(ONH, "feat/*.npz")))
 cent = {k: np.array(load(k)[1]['center'], float) for k in keys}
-refs = [k for k in keys if 'ses-OXF1PRI001' in k]
+refs = [k for k in keys if '_acq-standard' in k]
 CREF = np.mean([cent[k] for k in refs], 0)
 tpl_path = os.path.join(OUT, 'template.npy')
```

One removed line, one added, nothing else. The frozen file's SHA-256 at run time was `9c330f0a175962152f0f089008d5c6b42c7bf5e4d8195472da3076644af9274b`.

## 3. The denominators, with the split

| Quantity | Count |
| --- | --- |
| Participants | 148 |
| Volumes | 436 |
| STAND | 148 |
| HM1 | 141 |
| HM2 | 147 |
| All three conditions | 140 |

Seven participants lack HM1: sub-105822, sub-185823, sub-279373, sub-424015, sub-598630, sub-613957, sub-694330. One lacks HM2: sub-136038. No participant lacks both, which is why the count with all three is 140 rather than 132.

The pre-registration's section 6 floors therefore hold on the release as it stands: 140 clears the framing floor of 100 and the HM1 floor of 120, and clears the HM2 floor of 80.

## 4. The defect in the graded rule

Section 7 states the graded reading as HM2 dropping at least as far as HM1, written as though the same people supplied both. They do not: HM1 is 141 people and HM2 is 147, and the missing sets are disjoint. Read across two partly different panels, that comparison confounds the motion condition with who is in each panel.

The choice, stated plainly: the graded comparison is fixed on the 140 participants who have both motion conditions. The two aggregate rates already reported are not a substitute for it and are not used as one.

## 5. What must be computed, and what it licenses

On the 140, per person: rank-1 recovery under HM1 and under HM2 against the fixed gallery, then the paired comparison, with people resampled for the interval. Reported as the number of people whose HM2 recovery is below their HM1 recovery, the number in the opposite direction, the number identical, and the paired interval.

Until that is computed and inserted in a third dated addendum, the graded claim is not made. The absolute rates stand on their own panels and are unaffected: 0.1418 for HM1 on 141 people and 0.1156 for HM2 on 147, against a chance rate of 0.0068.

If the 140-person comparison cannot be computed from the run log, the graded claim is withdrawn and the motion arm reports the absolute rates only, in those words.

## 6. Status of the framing arm

The framing arm was held until this addendum was sealed, and this addendum is sealed. The framing arm may run. Its panel, floors, donor rule, sham band and decision rule are unchanged, and nothing in this addendum touches them.

## Freeze record

Second addendum sealed 2026-12-12 21:05:40 IST (+0530), after the motion arm and before any framing scoring. SHA-256 of the untouched body is recorded in the first line and in HASHES.md. The pre-registration and the first addendum are unedited.

**Source record**

- [Narai et al. (2022), Scientific Data: MR-ART](https://www.nature.com/articles/s41597-022-01694-8).
- [OpenNeuro ds004173](https://openneuro.org/datasets/ds004173).
