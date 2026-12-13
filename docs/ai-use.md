# AI use: four cases where the tool was wrong

This audit was produced with an AI assistant. Four places where it gave a confident answer that
turned out to be false are recorded here, because a note that lists only what the tool did well is
not a note. Each number below names the claim row that carries it.

**The blackout probe.** The obvious test of whether a model reads image borders is to black them
out. Blacking out the border moved the original model's own-class score by 0.028 (N52), which reads
as the model barely using it. Swapping in another subject's border moved the same score by 0.194,
and by 0.299 on a class-weighted refit (N51). The obvious design gave an answer seven times too
small (0.194 against 0.028), and it erred in the reassuring direction.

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

The pattern across all four is the same. Every claim that was properly checked came out smaller.
That is the argument for the harness in `research/`, which requires a written spec before the
numbers exist and a declared value behind every figure, rather than an argument for the tool.
