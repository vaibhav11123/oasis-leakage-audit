SHA-256 (body): 3ab22eb801761800bd89366fd2b97c031790c88be6c5864ed27ecf2d03ad91eb
# Execution addendum: MR-ART motion arm, a defect in lock 1 and its correction

## 1. What this is and is not

This is an addendum to the MR-ART pre-registration. It does not edit that document; its sealed body stands, with this addendum as the dated record of what ran and what the run exposed. It reports one completed arm, a wording defect in lock 1 that made the run unscorable as written, the correction, and one deliberate deviation in the code that ran. It is not a new pre-registration, and it does not touch the framing arm's decision rule, its floors or its panel.

## 2. What ran

The motion arm, on the 148 participants of ds004173, with a gallery built from their STAND acquisitions, chance set by the gallery size at 0.0068.

| Condition | Rank-1 recovery |
| --- | --- |
| STAND, no motion | 1.000 |
| HM1, low motion | 0.1418 |
| HM2, high motion | 0.1156 |

Paired against STAND, with people resampled, 10,000 draws: the HM1 drop is 85.8 points, interval 80.1 to 91.5; the HM2 drop is 88.4 points, interval 83.0 to 93.2. The graded direction that section 7 requires holds: the higher motion condition is not better than the lower one.

## 3. The defect, stated exactly

Lock 1 said the gallery is built from other participants, and that the evaluated person's own STAND is their reference and never enters the gallery as a distractor. Read as leave-the-person-out, that gallery contains no correct answer for the person being scored. The frozen readout's rank-1 is closed-set and raises when the true label is absent from the gallery, so the arm could not be scored at all under that reading.

The run therefore had to put the person's own STAND in the gallery as the target, with every other participant as a distractor. Three consequences follow, and they are the reason this addendum exists:

1. The STAND rate is 1.000 by construction. It measures that the pipeline can find an image it was given, not that it recognises a person.
2. The paired drop is a distance from that ceiling, not a measured baseline. The tolerance test in section 7 is therefore vacuous under the executed gallery, because any drop clears a band measured against a ceiling.
3. The four-count table degenerates: every motion failure is a STAND-only cell, and the table carries no information beyond the two rates.

## 4. The correction to lock 1

Gallery, as it should be read by a second person building it: the gallery is the participant's own STAND acquisition together with the STAND acquisitions of every other eligible participant, and it is the same gallery for every condition. The participant's own STAND is the target and is never removed; no other acquisition of that participant enters the gallery. Rank-1 is closed-set over that gallery, so chance is one over the gallery size, 0.0068 at 148.

## 5. Which number is primary, fixed before the framing arm runs

Primary: the absolute rank-1 recovery of each motion condition against the chance rate the gallery size sets. That is the informative quantity, because it does not depend on a baseline that is true by construction.

Secondary: the paired drop against STAND, reported as a distance from a ceiling and labelled as such, with the same person-level intervals.

The motion arm's reading under this rule: the readout recovers 14.2 per cent of low-motion and 11.6 per cent of high-motion queries where chance is 0.68 per cent. Motion damages the readout rather than destroying it, and the damage grows with motion. That reading is made on the absolute rates, not on the drops.

## 6. The deviation in the code that ran

One line of the frozen registration's template reference set was changed, because it scanned for an ON-Harmony scanner that MR-ART does not have. The change is a printed diff, and it was accompanied by a copy-check on the three matching functions to confirm nothing else moved. It is recorded here as a stated deviation so a reader can see it rather than infer it. No other line was changed, and no parameter, threshold or gallery rule was touched.

## 7. Open fields, to be filled before the framing arm runs

- The per-condition denominators. The rates above are as reported; the count of participants contributing to HM1 and to HM2 must be read from the run log and inserted, since the release has 8 participants missing one motion scan and the split is not recorded here.
- The printed diff from section 6, pasted in full.

The framing arm does not run until both are filled in a second dated addendum. Nothing else about the framing arm changes: its panel, floors, donor rule, sham band and decision rule stand as sealed.

## 8. What this addendum does not do

It does not reopen the pre-registration's panel, floors or framing rule. It does not report a framing result, because none has been scored. It does not claim that the corrected reading was fixed before the motion arm ran; it was fixed after, which is exactly why it is written down here rather than folded into the sealed body.

## Freeze record

Addendum sealed 2026-12-12 21:04:45 IST (+0530), after the motion arm and before any framing scoring. SHA-256 of the untouched body is recorded in the first line and in HASHES.md. The pre-registration body it amends is unedited.

**Source record**

- [Narai et al. (2022), Scientific Data: MR-ART](https://www.nature.com/articles/s41597-022-01694-8).
- [OpenNeuro ds004173](https://openneuro.org/datasets/ds004173).
