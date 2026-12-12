SHA-256 (body): 9a9263e9e30e8ebe8a7418d19535cc32cbcd1f11949d07dea59b56a8fb0850ae
# Fourth execution addendum: the five locks for the MR-ART framing arm

## 1. What this is, and the answer to the question that produced it

Before the framing arm runs, all five of its locks must be fixed in a sealed document: the readout, the donor assignment rule, the transform, the tolerance and the precision target. Three of the five were not fixed by the sealed pre-registration, and two were fixed only in principle with their measurement left open. This addendum fixes all five.

| Lock | What the sealed pre-registration said | Status before this addendum |
| --- | --- | --- |
| Readout | Section 3 deferred it: one existing readout, "recorded with the repository commit in a separate hashed addendum before scoring" | Open, because that addendum did not exist |
| Donor assignment | Section 8 named it as Vaibhav's call: one donor per person or a small fixed set | Open |
| Transform | Section 5 fixed the principles: rigid, no donor voxels, no nonrigid warp, no intensity transfer, restoration from the transformed image | Principles fixed, implementation open |
| Tolerance | Section 4 named the procedure, a within-panel sham round trip, and left the round-trip count and the band unfixed | Procedure fixed, measurement open |
| Precision target | Section 6's precision paragraph covers a paired binary change, which is the motion test. The framing arm had no numeric target | Open for this arm |

All five are fixed below before any framing score exists. They are fixed after the motion arm ran, and that is stated rather than glossed: the motion results are known to me, and none of them bear on any value here.

## 2. Lock 1: the readout

The readout is the repository's frozen registration pipeline, identified by the file that ran the motion arm, `register3_resumable.py`, at SHA-256 `9c330f0a175962152f0f089008d5c6b42c7bf5e4d8195472da3076644af9274b`, with the template reference set amended by the one-line diff recorded in the second addendum. What it produces per scan is the centre feature it writes to `feat/*.npz`; what it produces per query is a rank over a closed-set gallery by the similarity function as it stands in that frozen file. That function, its parameters and the preprocessing are unchanged between the three framing versions and between the framing arm and the motion arm. Nothing is refitted, retuned or recalibrated for the framing arm.

## 3. Lock 2: the donor assignment rule

The pool is the 140 participants with all three conditions and a STAND scan passing the quality gate, which is the same 140 the motion arm's closed comparison used. Participants are ordered by ascending subject identifier. A derangement of that order is drawn with seed 11, so the assignment is reproducible from the seed alone and holds no fixed points. Each participant receives exactly one donor, never themselves, and the donor's STAND scan is the only acquisition of the donor that is used. The assignment table is written out before any framing score exists and is not redrawn for any reason. A participant whose donor turns out to be unusable is dropped and reported with the drop count; nobody is re-paired.

## 4. Lock 3: the transform

Four operations, in this order, applied identically in every version:

1. Crop and pad the query to the geometry of the image it is being placed into, the participant's own STAND for the sham and Q3, the donor's STAND for Q2.
2. Estimate a single rigid transform from the query to that image with the same frozen registration the readout uses, and apply it.
3. Resample once, linearly, into the target grid, with zero padding at the edges. No intensity transfer, no nonrigid warp, no donor voxels.
4. Record the transform and its inverse.

The sham uses the identical code path with identity parameters: the participant's own crop box, the same padding, the same interpolation, and an identity rigid transform, applied and inverted the same way. Q3 restores the recorded inverse applied to the Q2 image, so it is the second version round-tripped rather than the untouched original. That distinction is what stops a restoration effect from being a restart.

## 5. Lock 4: the tolerance, and what this panel can and cannot measure

MR-ART has no repeated STAND acquisition, so the pipeline's own repeat variability cannot be measured on this panel. What can be measured is its round-trip residual: the difference between M after a sham round trip and M before it, computed per participant through the same code path as the real thing.

The equivalence band is the 2.5th to 97.5th percentile of that residual across the 140. The tolerance is the 97.5th percentile of the same distribution, taken on the absolute value: a donor-directed move counts only if it exceeds it.

This is a weaker tolerance than a true repeat would give, and it is reported as what it is: round-trip error, not acquisition repeatability. A result that clears it has cleared the pipeline's own handling noise, and that is the strongest claim this panel supports.

## 6. Lock 5: the precision target

The primary is a paired difference in M across the 140. The target is that the 95 per cent interval half-width on that difference is no wider than the central 95 per cent width of the sham band from lock 4. The comparison is deliberately scale-free, because the similarity units are the readout's own and a number chosen in them would be a guess dressed as a threshold.

If the interval is wider than the band, the arm is reported as inconclusive with its numbers. It is not reported as a small effect, and the target is not restated after the fact.

## 7. What remains unfixed, and why nothing that matters is

The alternative donor rule from section 8 of the pre-registration, a small fixed set of donors per participant, is not adopted. Adopting it now would be a change to this addendum, and a change means sealing it again before any score exists. That window closes when the first framing score is computed.

Nothing else about the framing arm is left open: its panel, its three versions, its primary outcome, its pass and fail conditions and its drop handling are as sealed, and the five locks above are now fixed in a hashed document dated before the run.

## Freeze record

Fourth addendum sealed 2026-12-12 21:07:16 IST (+0530), after the motion arm and before any framing score exists. SHA-256 of the untouched body is recorded in the first line and in HASHES.md. The pre-registration and the first three addenda are unedited.

**Source record**

- [Narai et al. (2022), Scientific Data: MR-ART](https://www.nature.com/articles/s41597-022-01694-8).
- [OpenNeuro ds004173](https://openneuro.org/datasets/ds004173).
