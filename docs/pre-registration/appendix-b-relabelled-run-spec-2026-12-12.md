sha256=416cd31d5fc530c0ebbdd06292dcc3077ee8f6036ef7a5abeb1a7b00d1668a8e frozen=2026-12-12T06:06:02+05:30 source=appendix-b-relabelled-run-spec-2026-12-12.md status=frozen | the line above this one is the only addition; everything below is byte-identical to source, check with: tail -n +2 appendix-b-relabelled-run-spec-2026-12-12.md | sha256sum
Appendix B. Execution specification for the relabelled development run

Added 06:06:02 IST on Saturday, 12 December 2026 (00:36:02 UTC), outside the hashed text, for the same reason as Appendix A: the freeze block's SHA-256 covers only the original .md file. The appendix has its own hash, recorded in the appendix header of the covering document and in the standalone file appendix-b-relabelled-run-spec-2026-12-12.md.

What this is. The primary route of Appendix A, fixed in writing before the run so that the run is mechanical and cannot be shaped by its own result.

1. Data. The full OASIS-1 release, not the Kaggle export. The export holds 58 CDR 0.5 subjects and cannot supply the clinical panel, and the relabelled run has to use the same 205 documented subjects so that the comparison between a label the pipeline was built for and one it was not is like for like. Same inclusion, same three raw MPRAGE repeats per person, same roles: repeats 1 and 2 are the two labelled training acquisitions, the third is the probe, never trained on and never used to fit any transform, no averaged volume anywhere in the chain.

2. Label. Sex, as recorded in the OASIS-1 clinical workbook for those 205 subjects: 69 male, 136 female. Base rate 34 against 66, stated beside the clinical 135 at CDR 0 and 70 at CDR 0.5.

3. Readout. Unchanged and refitted on the panel's own two training acquisitions with the sex label, so P(female) replaces P(impaired). Architecture, features, preprocessing, standardisation on training volumes only, five seeds and the fitting procedure all unchanged. Nothing is retuned for the new label.

4. Pairs. This is the one construction that depends on the label, so it is fixed here. Opposite-sex nearest-age pairs, one to one, disjoint, capped by the minority class at 69 pairs, with disjointness asserted in code. The targeted count follows the record's own rule, unpaired-majority count capped at the pair count: 136 females less the 69 paired leaves 67, so 67 targeted subjects, and both members of a targeted pair carry the other's label. Target selection at random with seed 20261212.

5. Control arm. The frozen code's own equal-count unrelated-swap rule, unchanged, with the label vector substituted. No new rule is introduced for it.

6. Discipline. The run folder comes before the result: command, seeds, input hashes, manifests, predictions, checksums and a regenerate script, written and hashed before anything is reported. The base rate is reported with the result, and the result is reported beside the clinical numbers rather than instead of them.

7. What would make this run degenerate, named now so it is recognised rather than explained away later. A readout that cannot separate the sexes above the panel's own baseline, or a pull that collapses to the same value for every person, in the way the three-epoch exposure fits did. If that happens it is the finding, and the 44/44 fallback becomes justified rather than convenient.

8. Why this was not run from the workspace that wrote the pre-registration, recorded so the reason is on the record before any fallback. That workspace holds neither the OASIS-1 release nor the frozen pipeline, and accepting the release's access form is an attestation in the user's name, which is not an agent's to sign. The run belongs to a workspace that holds both.

This appendix text was frozen at 06:06:02 IST on Saturday, 12 December 2026 (00:36:02 UTC). Its SHA-256 is recorded in the appendix header of the covering document.
