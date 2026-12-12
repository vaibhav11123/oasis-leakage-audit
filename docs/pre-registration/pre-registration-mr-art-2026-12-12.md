SHA-256 (body): f6539d20925d7ff6d736dab3001f5fb8c06287c18f249aad8aca1f4d85d42aad
# Pre-registration: MR-ART, real motion and the framing swap

## 1. What this is and is not

This fixes two tests on one open panel before any image is scored. It measures whether the frozen readout loses identity when the same person's scan carries real head motion, and whether it follows a swapped framing. It is not a verification of any figure reported on another cohort, and it does not stand in for the cue-swap arm on a panel with true repeats. No image was scored, no count taken and no retrieval run in preparing this document.

## 2. Position, evidence and how this relates to the other arms

Narai et al. (2022) describe MR-ART: 148 healthy adults, 95 female, aged 18 to 75, median 25.16, scanned in Budapest between 2019 and 2021 on one Siemens Prisma 3 T with a 3D MPRAGE at 1 mm isotropic, three acquisitions per person in the same session, still (STAND), low motion (HM1, five cued nods) and high motion (HM2, ten cued nods), nodding in the sagittal plane. Facial information was removed with PyDeface. Clinical artefact scores from neuroradiologists (1 good, 2 medium, 3 bad) and MRIQC 0.16.1 metrics ship with the scans. The paper states that one of the HM1 and HM2 scans is missing for 8 participants, which puts the volume total at 436 rather than 444. [Paper](https://www.nature.com/articles/s41597-022-01694-8) · [Dataset](https://openneuro.org/datasets/ds004173) · data citation 10.18112/openneuro.ds004173.v1.0.2

Two consequences drive the design. Motion here is an intervention performed at acquisition, not one we synthesised, so a change in the readout cannot be attributed to our own edit code. And the panel has no repeated still acquisition, so it cannot measure the pipeline's own repeat variability; the cue-swap document measures that on a panel with real repeats and remains the primary test of the framing question there.

The relation between the arms, stated so a reader need not infer it: this is the first arm to run and the first to report, because the data is open and needs no access approval. Its motion test is primary and exists nowhere else. Its framing test is a second, independent test of the same question on real acquisition-time data, reported separately and never pooled with the cue-swap result. Neither arm's result can cancel the other's.

## 3. Lock 1: model and gallery

Freeze one existing readout, its preprocessing and similarity metric, recorded with the repository commit in a separate hashed addendum before scoring. One gallery for the whole experiment, built from STAND acquisitions of other participants, held fixed across every condition and every query version. The evaluated person's own STAND scan is their reference and never enters the gallery as a distractor. No per-condition calibration, no refitting, no gallery changes.

## 4. Lock 2: error metric

Two endpoints, computed separately and reported in separate tables:

**Motion.** Per person, rank-1 recovery of the HM1 and the HM2 query against the fixed gallery, and the similarity of each to the person's own STAND reference. Paired by person; intervals resample people, never scans. Report the four counts (recovered under both, HM1 only, HM2 only, neither) for HM1 against STAND and for HM2 against STAND.

**Framing.** On STAND images only, so that the cue test is not confounded with motion: donor similarity minus own-person similarity, called M, at three versions, being own framing with a matched sham, donor framing and head placement, and own framing restored. The donor score is reported alongside M so that a fall in own similarity alone cannot masquerade as donor attraction. The equivalence band for recovery is measured in this panel before the swap is scored, as the spread of M across repeated sham round trips on the same STAND images.

## 5. Lock 3: comparison baseline

STAND is the baseline for the motion test and the query image for the framing test. HM1 and HM2 are compared against it, never against each other as if they were independent. The framing transform is rigid, carries no donor voxels, no nonrigid warp and no intensity transfer, and the restoration starts from the transformed image rather than from an untouched original. The release's clinical artefact score per scan is reported as a stratifier, descriptively, and never used to select which scans enter after outcomes are seen.

## 6. Lock 4: panel and eligibility, before any count

An eligibility table first, one row per participant: which of STAND, HM1 and HM2 exist; the release's clinical score for each; whether MRIQC derivatives are present; and a defacing check on the STAND scan against the frozen readout's input requirements. No scores, no retrieval, no similarity at this stage.

Floors, fixed now:

| Arm | Report a comparison | Descriptive only | Not answerable |
| --- | --- | --- | --- |
| Motion, STAND against HM1 | 120 or more with both usable | 60 to 119 | below 60 |
| Motion, STAND against HM2 | 80 or more with both usable | 40 to 79 | below 40 |
| Framing on STAND | 100 or more with a usable STAND | 50 to 99 | below 50 |

HM2 is floored separately and lower because a badly corrupted scan may yield no output at all from the frozen readout, which is a property of the readout rather than a smaller effect.

Precision, for a paired binary change at n = 140: a half-width near 10 points holds while discordance stays at or below about 36 per cent. The formula and the arithmetic are the same as in the scanner document: 100 x 1.96 x sqrt(d/n). If the realised interval is wider than the frozen target, the arm is reported as underpowered with its numbers, never as a small effect.

## 7. Decision rule

**Motion, pass:** rank-1 recovery falls from STAND to HM1 beyond the frozen sham tolerance with an interval excluding zero, and the HM2 drop is at least as large as the HM1 drop. The graded reading is what makes the panel a test of sensitivity rather than of a single degraded condition.

**Motion, fail:** HM2 is not worse than HM1, in which case the intended dose did not materialise and the graded claim is withdrawn; or the readout returns no usable output on most HM2 scans, in which case the finding is a failure of the readout on corrupted input and is reported in those words.

**Motion, null:** no drop from STAND to HM1 is reported with the same table and intervals as a pass, as insensitivity to real motion at this precision. That is a substantive result about the pipeline and will not be written as a failed experiment.

**Framing, pass:** M rises toward the donor beyond the within-panel sham band with an interval excluding zero, the donor score itself rises, and the restoration contrast falls inside the measured equivalence band.

**Framing, fail:** own-match deterioration without donor attraction is the damage case; a donor-directed move without restoration does not isolate the cue. Precision shortfall is reported as inconclusive.

No result from either endpoint licenses a claim about who is susceptible, and no endpoint is pooled with the cue-swap panel.

## 8. Undecided at this freeze

- **Donor assignment and the number of framing versions per person, Vaibhav's call.** A seeded derangement over STAND images with donors drawn from other participants is the proposed rule; whether one donor per person or a small fixed set is used decides the cost of scoring and must be fixed before the seed is drawn.
- **Execution addendum:** exact readout and commit, sham and restore implementation, the sham round-trip count that fixes the equivalence band, the participant-level interval method, and the sparse-case rule. Freeze these with no swap or motion outcome inspected; nothing runs until the addendum is hashed.
- **Unverified:** the usable count. 140 is arithmetic from the paper's statement that 8 participants lack one motion scan, not a figure read from the manifest, and quality gating will reduce it further. Also unverified: whether defacing preserves what the frozen readout needs, how many HM2 scans the readout can process at all, and the licence terms at the record level, which Vaibhav reports verifying himself and which this document therefore cites as his check rather than mine. Inter-rater agreement is not reported in the release, since each scan carries one rater's score. **Design-changing check:** if the frozen readout cannot produce an output on most HM2 scans, the graded-motion arm collapses to a statement about the readout's operating envelope, and the sensitivity claim in section 7 cannot be made on this panel at all.

## Freeze record

Protocol draft sealed 2026-12-12 20:49:05 IST (+0530), before any eligibility count or scoring. SHA-256 of the untouched body is recorded in the first line and in HASHES.md. No repository commit, registration or access approval is claimed. Outstanding locks are filled in a separately dated and hashed addendum; the sealed body is never edited.

**Source record**

- [Narai et al. (2022), Scientific Data: MR-ART, 148 adults, STAND, HM1 and HM2, 8 participants missing one motion scan](https://www.nature.com/articles/s41597-022-01694-8).
- [OpenNeuro ds004173, data citation 10.18112/openneuro.ds004173.v1.0.2](https://openneuro.org/datasets/ds004173).
