# The seven frozen documents, and how to check them

Each file here carries one added first line. For the five Dallas documents that line
holds the sha256, the freeze timestamp, the source file name and the status; the two
documents added on 12 December carry the sha256 only, and their freeze timestamp comes from
their own Freeze record section, which is quoted in the table below. Everything below the
first line is byte-identical to the frozen original in every case. Check any of them with:

    tail -n +2 pre-registration-dallas-magnitude-2026-12-12.md | sha256sum

and compare with the hash in the first line. All five were checked that way before they
were committed here; the hashes below are what the first lines say and what the bodies
compute to.

| file | sha256 of the body | frozen | status |
| --- | --- | --- | --- |
| `pre-registration-dallas-magnitude-2026-12-12.md` | `209c30c27101fc220f7bc3749456ed55cca1d0fc73a74004d160ea43d24ac145` | 2026-12-12T06:04:44+05:30 | frozen |
| `appendix-a-d1-decision-2026-12-12.md` | `f9034ac17ab85c0e9a8e3c295f2404b3e30a594e9e8bdb2ebb2337dbdddcfc1b` | 2026-12-12T06:05:33+05:30 | frozen |
| `appendix-b-relabelled-run-spec-2026-12-12.md` | `416cd31d5fc530c0ebbdd06292dcc3077ee8f6036ef7a5abeb1a7b00d1668a8e` | 2026-12-12T06:06:02+05:30 | frozen |
| `appendix-c-panel-count-correction-2026-12-12.md` | `487a9b62e22c679a398c8cc3613dcd7bb208b06a1caa288ec8316d7b4c9d7042` | 2026-12-12T06:44:24+05:30 | withdrawn-by-appendix-d |
| `appendix-d-panel-count-retraction-2026-12-12.md` | `48fda1a48c0df29e29cca04ceb59e5d7577442004646f02bda687c27f198c1e6` | 2026-12-12T06:45:29+05:30 | frozen |
| `pre-registration-adni1-scanner-2026-12-12.md` | `408694040df8b85e6bdd3d6ca33ebe2714ad5d4d9163e7d184972858c69fce39` | 2026-12-12T20:40:05+05:30 | sealed-draft, re-sealed before any run |
| `pre-registration-cue-swap-2026-12-12.md` | `4d5bb3acf60a73b6ec229ec8d109a8678a4d67713ca095e49fd747cddcacec77` | 2026-12-12T20:40:05+05:30 | sealed-draft |
| `pre-registration-mr-art-2026-12-12.md` | `f6539d20925d7ff6d736dab3001f5fb8c06287c18f249aad8aca1f4d85d42aad` | 2026-12-12T20:40:05+05:30 | sealed-draft |
| `execution-addendum-mr-art-motion-2026-12-12.md` | `3ab22eb801761800bd89366fd2b97c031790c88be6c5864ed27ecf2d03ad91eb` | 2026-12-12T20:49:00+05:30 | sealed-addendum |
| `execution-addendum-mr-art-graded-withdrawal-2026-12-12.md` | `7436aa157a547a55d8fc2dd8433685252acc7cd744a54d1ad3eddce9c2a7ced6` | 2026-12-12T21:06:00+05:30 | sealed-addendum |
| `execution-addendum-mr-art-denominators-2026-12-12.md` | `f68e68a189c78de3919b67a93674a983046db9bbb8c21fefa9140ce30626b1c6` | 2026-12-12T21:05:00+05:30 | sealed-addendum |
| `execution-addendum-mr-art-framing-locks-2026-12-12.md` | `9a9263e9e30e8ebe8a7418d19535cc32cbcd1f11949d07dea59b56a8fb0850ae` | 2026-12-12T21:07:00+05:30 | sealed-addendum |
| `pre-registration-probe-mask-control-2026-12-12.md` | `63e3afdbca622e6da47a34ea53dfc334e6e481dcb54e3de35775fac3759b0e62` | 2026-12-12T22:31:58+05:30 | sealed-draft, unrun |

The ADNI document was re-sealed before any execution, to add the holder-run route in its
section 8: an approved data holder runs the frozen audit in their own environment and returns
permitted aggregate outputs and a run log, which is a way to verify those numbers without this
repository holding the data. Its earlier seal, hash
`878b88c40dd45ca252f76ef5c397bd188e7af688662b17a126392991738c449b`, is superseded and is
recorded here rather than dropped, because the record should show the change rather than the fact
that a change happened. Nothing had run under the earlier seal.

The sealed drafts are protocols for tests that have not been registered and have not been
run: no ADNI access was requested for the scanner arm, no dataset was accessed or panel
reserved for the cue-swap, and neither has scored anything. Their own Freeze record sections
say so, and each records that no repository commit or registration is claimed. Their hashes
were verified the same way as the five above, and their entries were merged into this table
from the HASHES.md that accompanied them.

All eight documents this table lists are in the directory, and each body hash was recomputed from
line 2 down when it was committed. The probe pre-registration is a separate study on the
258-feature linear model and is not evidence about the ResNet architecture.

The MR-ART release has 148 adults, but eight are missing one of the two motion conditions, so the
panel with all three acquisitions is 140 before any quality gate and the release carries 436 T1w
volumes, not 444. There is no repeated still acquisition in it, so the panel cannot measure the
pipeline's own repeat variability, which is why the framing arm takes its equivalence band from a
within-panel sham round trip instead of importing a tolerance.

`appendix-c-panel-count-correction-2026-12-12.md` is **withdrawn by Appendix D** and
stays in the directory anyway. That is deliberate. A frozen document that is wrong in a
known way is evidence of what was pre-registered, and Appendix D is its retraction;
removing it would leave a gap in the record where a mistake used to be. Its own status
line says `withdrawn-by-appendix-d`.

## Hashing a Google Docs export will not match

The documents were drafted, hashed and appended to a Google Doc. If you export the same
text from the Doc, its sha256 will not equal these values: the Doc carries appendix
header lines that these files do not. These files are the frozen artefacts; the Doc is
where they were read.

## What the checker checks, and what it cannot

`check_preregistration_numbers.py` produces no number that appears in the paper. It
reproduces the arithmetic and the panel counts inside the pre-registration so the
document can be checked against the public release rather than trusted:

- the Dallas panel counts: 464 participants, 253 aged 60 or over at wave 1, 162 with a
  wave-2 MRI age, and among those 162 exactly 88 with a wave-3 MRI age and exactly those
  88 holding a wave-3 T1w, which is the panel. A wider count of 91 exists over all people
  aged 60 or over at wave 1; the three extra people have no wave-2 session at all, so
  they fail the two-acquisition requirement rather than a wave-3 one.
- the sex balance, the MMSE range and the two mean gaps.
- the tolerance table from half-width(N) = 0.06 * sqrt(58 / N), rounded up.

It cannot check the prose of any of these documents, only the counts and the arithmetic.
It needs `participants.tsv` from ds004856, which is CC0 and public but not redistributed
here:

    curl -O https://s3.amazonaws.com/openneuro.org/ds004856/participants.tsv
    python3 check_preregistration_numbers.py participants.tsv

With `--check-files` it also lists the public bucket, so it needs network access to
s3.amazonaws.com. Appendix C of the document is withdrawn by Appendix D, and the checker
follows Appendix D; its own docstring states the population it counts so the mistake
Appendix C made cannot be repeated silently.
