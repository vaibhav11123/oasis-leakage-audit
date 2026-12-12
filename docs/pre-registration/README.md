# Pre-registration

Eight frozen documents, the checker that reproduces their arithmetic, and the hashes that
tie the two together.

| file | what it is |
| --- | --- |
| `pre-registration-dallas-magnitude-2026-12-12.md` | the pre-registration: the Dallas panel counts, the magnitude probe, the tolerance table |
| `appendix-a-d1-decision-2026-12-12.md` | the D1 decision, recorded before the run |
| `appendix-b-relabelled-run-spec-2026-12-12.md` | the relabelled run's specification |
| `appendix-c-panel-count-correction-2026-12-12.md` | a panel-count correction, **withdrawn by Appendix D**, kept as evidence |
| `appendix-d-panel-count-retraction-2026-12-12.md` | the retraction of Appendix C |
| `pre-registration-adni1-scanner-2026-12-12.md` | the ADNI1 scanner-penalty protocol: sealed draft, not registered, no ADNI access requested |
| `pre-registration-cue-swap-2026-12-12.md` | the cue-swap protocol, with the PIN pose test as an independent check inside it: sealed draft, not registered, nothing scored |
| `pre-registration-mr-art-2026-12-12.md` | the MR-ART protocol: real motion at three levels and the framing swap, 140 people with all three acquisitions before quality gating, sham round trip for the equivalence band |
| `check_preregistration_numbers.py` | reproduces the counts and the arithmetic; produces no number in the paper |
| `README_checker.md` | the checker's own README, as delivered |
| `HASHES.md` | the five hashes, the check command, and why a Google Docs export will not match |

The two sealed drafts are newer than the rest and were written to this convention rather than
delivered with it: their first line carries the body's sha256 and nothing else, and the freeze
timestamp is in their own Freeze record. They are protocols for tests that have not run.

## Read them as the state of the record, not as the current result

These five are frozen records of what was fixed before the runs, shipped byte-identical to
what was frozen, with the hashes to prove it. Where one of them describes the magnitude
test as still to be run, the paper's section 4 records that a magnitude test has since been
run and failed. That test is not the Dallas test these documents fix: it was fixed at 07:10
on the export's own panels, with an R squared and an MAE bar rather than the Dallas margin,
so the Dallas route this directory pre-registers was not the one that ran.

## Check a document rather than trust it

Each document's first line carries its sha256. The body below that line is byte-identical
to the frozen original, so:

    tail -n +2 appendix-a-d1-decision-2026-12-12.md | sha256sum
    # expect f9034ac17ab85c0e9a8e3c295f2404b3e30a594e9e8bdb2ebb2337dbdddcfc1b

Do that for all five; `HASHES.md` lists the expected value for each. All five were
verified that way before this directory was committed.

## Check the counts

    curl -O https://s3.amazonaws.com/openneuro.org/ds004856/participants.tsv
    python3 check_preregistration_numbers.py participants.tsv

ds004856 is CC0 and public, so no account is needed. The checker cannot check the prose,
only the counts and the arithmetic; and it produces no result that appears in the paper,
which is why it sits here rather than in an experiment directory.
