# Path three: one deterministic readout, three conditions, retained paired scores

Run 13 December 2026. Panel and acquisitions exactly as the gate folder: 205 documented OASIS-1 subjects at CDR 0 or
0.5 with at least three raw MPRAGE repeats, 70 disjoint same-sex nearest-age pairs, 65 targeted, 65 unpaired controls
used as the unrelated-swap pool. Features 16x16x32 from the repository's `feat.py`.

Readout: the 5-nearest-neighbour vote fraction for the changed class. Deterministic, no seed, no fitting. Gallery is
all 205 subjects' first two acquisitions, 410 rows; the query is each subject's frozen last repeat; similarity is
cosine on features standardised on the gallery.

Conditions: recorded labels; own-person corruption, both training scans of the 65 targeted relabelled to the other
class; unrelated corruption, both training scans of the 65 unpaired controls relabelled, which is 65 subjects and 130
label changes against the targeted arm's 65 subjects and 130 label changes.

## The vote counts, and what the 0.702 is

Per-rank counts of changed-class votes over the 65 targeted, ranks 1 to 5 out of 65 each:

| arm | rank 1 | 2 | 3 | 4 | 5 | sum | fraction of 325 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 65-swap | 65 | 65 | 30 | 32 | 32 | 224 | 0.689 |
| 140-swap | 65 | 65 | 32 | 35 | 31 | 228 | 0.702 |

The 0.702 confirms, and it belongs to the 140-swap arm. The 65-swap arm gives 0.689. Any sentence quoting 0.702 has to
name the arm, because the two arms differ on exactly this quantity. This is a vote count, not a magnitude: it answers
how much of the vote moves, not how often the class wins. The hard adoption figure, 49 of 65 under a five-neighbour
majority, reproduces exactly here, and the four-neighbour tie split comes out 40 favour and 25 tie against the
displayed 39 and 26, one subject apart.

## The three-condition effect

Signed effect is the vote fraction under own-person corruption minus the same fraction under unrelated corruption, per
subject, bootstrapped over pairs, 2,000 draws, seed 11, recomputed from `scores_per_subject.csv` by
`recompute_from_scores.py`.

| subset | n | effect | interval |
| --- | --- | --- | --- |
| all targeted | 65 | 0.391 | [0.318, 0.468] |
| direction matched | 33 | 0.200 | [0.105, 0.297] |
| no direction match available | 32 | 0.587 | [0.506, 0.670] |

Mean vote fractions on the targeted subjects: 0.314 recorded, 0.689 under own-person corruption, 0.298 under
unrelated corruption.

`recompute_from_scores.py` is the source of these intervals. `results.json` carried two of them from a different
bootstrap stream and has been corrected to agree with it; the correction and its cause are recorded in that file's
`corrections` block. The point estimates are identical in every source and none of them moved.

## Direction matching, and how many could not be matched

The unrelated pool is the 65 unpaired controls, every one of them CDR 0, so the unrelated arm can only flip labels
0 to 1. The 65 targeted split 33 who are CDR 0 and therefore corrupted 0 to 1, which the pool matches in direction,
and 32 who are CDR 0.5 and corrupted 1 to 0, which no available subject can match in direction because all 70
impaired subjects sit inside the pairs.

So 32 of 65 are unmatched, and the consequence is not small. Pooled with equal weight per subject, the 32 contribute
18.8/65 = 0.289 of the all-targeted 0.391 and the matched 33 contribute 6.6/65 = 0.102. The all-targeted figure sits
0.191 above the matched 0.200, which is exactly (32/65) x (0.5875 - 0.200): that gap is a difference between two
populations, not an inflation of one population by the comparator, because restricting to direction-matched subjects
also changes which subjects are being described. An earlier draft of this file said "0.300 of the all-targeted 0.391
is a direction difference"; 0.300 is not the pooled share under equal weights and should not be quoted. The
defensible magnitude on this readout is the matched 0.200.

## What the 0.200 has passed: the sign-flip

A sign-flip randomization test on the 33 direction-matched subjects, 20,000 draws, seed 11: observed 0.200, one-sided
p 0.0002 (`signflip_matched.json`). Every one of the 33 sits in its own pair, so this test is already at the pair
level. Enumerated exactly over all 2^33 sign assignments of the 33 paired effects (each a multiple of 0.2, observed
sum 6.6): 1,855,872 of 8,589,934,592 assignments reach or exceed the observed sum, p = 2.161e-4 counting the observed
assignment, and 7.331e-5 under the strict convention that counts only assignments strictly above it. An earlier draft
said "below 0.0001", which is the strict convention stated as if it were the p; the figure to quote is 2.2e-4 unless
the convention is named.

That is a valid test for a paired design. It is not a label permutation.

## Why there is no label permutation here, and what stands in for one

No label permutation is available from the retained scores, and a reader should not go looking for one. A label
permutation at the matched-pair level would recompute each subject's vote fraction under a corruption assignment that
was never run: the same subject corrupted while a different set of others is not, or the other member of the pair
corrupted. `scores_per_subject.csv` holds the three conditions that were run and nothing else, so any permutation
built from it substitutes an observed score from a different configuration. What that yields is a reference
distribution for a subset of the panel, not a test of the contrast.

Four such reference distributions were computed, differing only in which subjects are eligible to be drawn. Full
definitions, draws and quantiles are in `permutation_reference.json`, regenerated from the CSV by
`permutation_reference.py`:

| scheme | drawn | null centre | null sd | 95th pct | one-sided p |
| --- | --- | --- | --- | --- | --- |
| A | 33 of the 70 CDR 0 pair members, one per pair, two 0 to 1 flips each | 0.003 | 0.042 | 0.073 | 0.00005 |
| B | 33 of the 70 pairs, both members pooled, about 66 subjects | 0.196 | 0.029 | 0.242 | 0.45 |
| C | 33 of the 65 targeted subjects | 0.391 | 0.040 | 0.455 | 1.00 |
| D | 33 of the 140 paired subjects | 0.196 | 0.057 | 0.291 | 0.47 |

The eligible population is the whole story. A keeps the observed structure, 33 subjects one per pair with two 0 to 1
flips each, and puts the null on zero, which is where a randomization null for this contrast belongs. B and D admit
the CDR 0.5 subjects, whose own corruption runs 1 to 0, so they change the direction and the size of the eligible set,
and 0.200 becomes ordinary against them. C draws from the targeted subjects, whose mean is the 0.391 being decomposed,
and the null lands on the observation. None of the four is a label permutation and none should be called one.

An earlier draft of this file reported a label permutation at pair level, with a null centred below the panel mean
and a p near 0.03, and derived an "own-record component" from it. That result is withdrawn and no permutation p is
reported here. Its null centre does not reproduce from `scores_per_subject.csv` under any pair-level scheme: it sits
between the eligible-subject null of 0.003 and the panel mean of 0.196, and 300 draws carry a Monte Carlo error of
0.0019 on the centre, so the gap is not noise. `permutation_reference.json` records the withdrawn values and the
reason, so the trail survives without any of those numbers being quotable from this README.

## The four locks, and when they were written

Retrospective, and this paragraph exists because this was not a pre-registration. The evaluation keys (the 140 paired
subjects' frozen last repeats, paired as 70 same-sex nearest-age pairs), the score direction (the changed class is the
label the corruption assigned, which is the class the subject did not have, and movement toward it is positive), the
flip counts by source class (33 CDR 0 corrupted 0 to 1, 32 CDR 0.5 corrupted 1 to 0, and the unrelated pool 65 CDR 0
all flipped 0 to 1) and the paired contrast (own-person vote fraction minus unrelated vote fraction, averaged over the
targeted and, for the headline figure, over the 33 direction-matched subjects, bootstrapped over pairs) were all
written into this README after the run had produced its numbers. They are stated so the choices are visible, not
claimed as fixed in advance.

The restriction behind the headline is retrospective too, and it is the most consequential of the five: the primary
magnitude is computed on the 33 direction-matched subjects only, and that subset was chosen after the fit, once the
direction split had been measured. The full targeted 65 give 0.391. What this run can claim is that corrupting a
CDR 0 target's own record moves this readout by 0.200 against a direction-matched unrelated comparator, with that
restriction stated. What it cannot claim is that 0.200 is a pre-registered confirmation, and it cannot rule out that
the readout, the direction convention, the flip counts or the subset were chosen because they produced this number.

## Reproduce

```sh
OASIS_AUDIT_DATA_ROOT=/path/to/staged-root python3 path3.py ./out
python3 recompute_from_scores.py out/scores_per_subject.csv
python3 permutation_reference.py out/scores_per_subject.csv out/permutation_reference.json
```

Inputs are the same 796 staged volumes and `sessions.parquet` as the gate folder; hashes there.
