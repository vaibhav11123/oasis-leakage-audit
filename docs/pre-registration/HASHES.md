# The five frozen documents, and how to check them

Each file here carries one added first line: its sha256, the freeze timestamp, the
source file name and its status. Everything below that line is byte-identical to the
frozen original. Check any of them with:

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
