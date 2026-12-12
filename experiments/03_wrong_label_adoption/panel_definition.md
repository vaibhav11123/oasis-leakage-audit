# Panel definition, from 205 to 65 targeted and 75 untouched

1. Source. Official OASIS-1 release (436 sessions, 416 participants), individual raw MPRAGE acquisitions only.
2. Documented clinical label. Participants with CDR recorded as 0.0 or 0.5 and at least three raw MPRAGE
   repeats: 205. (CDR 1.0 and 2.0 excluded, CDR blank excluded: 231 excluded.)
   Split: 135 CDR 0, 70 CDR 0.5.
3. Evaluation eligibility. Every one of the 205 has at least three repeats, so all 205 are eligible; none dropped.
4. Pairs. The 70 CDR 0.5 participants are the minority class and each is paired once. Pairing rule: same sex,
   nearest age, one to one, disjoint; greedy over the minority class sorted by age. Result: 70 pairs, 140
   evaluation subjects, disjointness asserted in code. Age differences are not constrained by a caliper.
5. Untouched. 135 CDR 0 minus 70 used as controls = 65 unpaired CDR-0 participants. They are the donor pool
   and the unrelated-swap pool; they are never evaluated.
6. Targeted. The rule is: target as many subjects as there are unpaired controls, capped at the pair count.
   min(70 pairs, 65 unpaired controls) = 65 subjects, drawn at random from the 140 by seed 7. The 65 are 33
   CDR 0 and 32 CDR 0.5, so training class counts move from 270/140 to 268/142; the swap is not class-preserving
   at 65 and is exactly class-preserving at 140.
7. Untouched within the evaluation set. 140 - 65 = 75.
8. Arms. correct (recorded labels), 65-swap (labels exchanged for the 65 targeted subjects only), 140-swap
   (labels exchanged for all 140 evaluation subjects), donor (each targeted subject's training images replaced by a
   matched unpaired control's, carrying the subject's own label) and unrelated-swap (65 unpaired controls' labels
   flipped, no evaluation subject touched). The 65-swap arm is magnitude-matched to the unrelated-swap arm at 65
   subject-level label flips.
9. Acquisition assignment. Training acquisitions mpr-1 and mpr-2. The evaluation acquisition is the last raw
   repeat (mpr-4, or mpr-3 where only three exist). It is never trained on and never used to fit any transform.

Counts: 436 sessions -> 416 participants -> 205 documented with >=3 repeats -> 70 pairs (140 subjects) + 65
unpaired controls -> 65 targeted, 75 untouched within the evaluation set.
