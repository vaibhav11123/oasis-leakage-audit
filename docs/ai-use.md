# AI use: six cases where the tool was wrong

This audit was produced with an AI assistant. Six places where it gave a confident answer that
turned out to be false are recorded here, because a note that lists only what the tool did well is
not a note. Each number below names the claim row that carries it.

**The arm identity (lead case).** A recomputation of the 5-NN wrong-label decomposition came out at
0.3877 where the retained contrast was 0.375, and it was reported as sitting between the two retained
terms with the difference put down to a rank tie at the fifth neighbour. The totals were never in
doubt: 224, 102 and 97 changed-class votes were right as recorded. What was wrong was the reading
of which arm the 224 belonged to. Taking it for the 140-swap made the recomputation look four
votes off, and the tie was a plausible explanation that nobody had tested. A per-target trace over
one held neighbour list settled it: no target has a tie at the fifth neighbour, and the same list
reproduces 102 and 97 exactly, which leaves the arm labels as the only remaining difference. The
224 is the 65-target swap, and read as that arm the recomputation reproduces all four contrasts
exactly, 0.37538 and 0.38769 own minus recorded, 0.39077 and 0.40308 own minus unrelated (N70).
The wrong number stood in this document for twenty minutes before the trace was run. That is the
clearest picture of what the tool got wrong, how the verifier exposed it, and what was corrected.

**The blackout probe (design lesson).** The obvious test of whether a model reads image borders is to
black them out. Blacking out the border moved the original model's own-class score by 0.028 (N52),
which reads as the model barely using it. Swapping in another subject's border moved the same score
by 0.194, and by 0.299 on a class-weighted refit (N51). The obvious design gave an answer far smaller
than the swap (0.194 against 0.028), and it erred in the reassuring direction. The two numbers are
different edits against different references, so the comparison is a direction and not a ratio. The
frozen four-arm refit (RF01–RF04) later separates the edit operation (self-paste Δ 0) from donor
border swaps (0.788 → 0.582 opposite-class); that is the Task 3 answer the 3-pager leads with.
Blackout and donor swap are different interventions; they are not the same experiment as the
four-arm AUROC panel.

**The permutation test.** A label permutation was reported at the matched-pair level, with the null
centred below the panel mean, and the result was withdrawn. An independent rebuild from the same
per-subject scores could construct no pair-level scheme centred where the reported null sat: the
four reference distributions it could build, in
`research/path3_out/delivered/permutation_reference.json`, put the null centre at zero under the
design's own structure, on the panel mean when the impaired subjects are admitted to the draw, and
on the observation itself when the draw comes from the targeted subjects. The reported centre
corresponded to no statistic the retained scores support. The deeper limit is that a true label
permutation is not computable from retained scores at all, because it needs a score under a
corruption assignment that was never run.

**The share of effect.** A decomposition reported that the 32 direction-unmatched targets carried a
share of the pooled 0.391 (N39) that the pooled arithmetic does not give. Under equal weight per
subject the 32 carry 0.587 against the matched 33's 0.200 (N44, N43), so most of the pooled figure
comes from the subjects the comparator cannot match. The difference is small and the error
underneath it is not, because the gap between 0.391 and 0.200 is a change of population rather than
an inflation of one, and the original sentence implied the second.

**The re-run comparison.** A verification script bound an experiment's two output keys to the wrong
arms, which turned a re-run that reproduces the delivered numbers into a page of disagreements
across the values it compares. With the binding corrected, no value disagrees and every one was an
artefact of the script, `experiments/03_wrong_label_adoption/verify_movement_rows.py`.

**The silently resumed fit.** A refit was reported as reproducible because a second run reproduced the
first one's fitted arrays byte for byte. It had not: the fit stage loaded any checkpoint already in its
work directory without recording that it had, so the second run began from the first run's weights and
could only ever agree with it. The same defect explains the 14 December bundle: its run log begins at
19:50:31 with random fold 2 already trained to the end, two of its ten fits have no invocation recorded
at all, and nothing in it says whether they began from the seed. The guard is now in the code
(`experiments/16_cnn_reconstruction_sweep/code/run1_fit.py`): a fit refuses to start from an existing
checkpoint without `--resume`, and every meta file records `started_from`, either the checkpoint's
sha256 or the string `seed`. The two number sets in
`research/cnn_refit_20261215/refit_receipt.json` are what that guard exposed: two hosts, each
reproducing itself exactly, and only one of them re-runnable here.

The pattern across the first cases is the same. Every claim that was properly checked came out smaller
or corrected. The arm-identity case runs the other way, and is the more useful one to leave in the
lead: a right number attached to the wrong arm, corrected only because a check was run that could
have broken it. That is the argument for the harness in `research/`, which requires a written spec
before the numbers exist and a declared value behind every figure, rather than an argument for the
tool.
