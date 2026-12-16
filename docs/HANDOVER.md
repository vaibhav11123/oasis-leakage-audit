> **Status: historical / maintainer notes.** Not the FAU 3-page argument; see [docs/submission.pdf](submission.pdf) and the root [README](../README.md).

# Handover

The deliverable is three documents in `docs/` and the repository that produces them: the long
copy at 20 pages, the short copy at 13, and the submission copy at 3, which is the one written to
the assignment page limit and the one to send. The head of the default branch is whatever
`git log -1` prints in a clone. `make check` and `make test` run clean on that tip. The AI-use
note at `docs/ai-use.md` names six cases where the tool was wrong.

The repository is on GitHub at `https://github.com/vaibhav11123/oasis-leakage-audit`. Making the
repository public is a separate owner action from pushing commits.

`docs/WORK.md` is the brief for someone arriving cold: the question, the answer, the map of the
repository, every line of work with its status, the four findings that changed the documents, how
to reproduce a number, what is not known, and two reading orders.

`research/research-map-20261213.pdf` is the working research map and method document, kept as
delivered as the record of how the work was organised. Its first page carries a notice saying so,
and that the body behind it is unaltered. It is superseded by the long copy and the submission
copy wherever the two disagree, and it carries claims since withdrawn, including the historical
retrieval figure and the pre-258-feature framing: read those two, not this one.

One question in the science is still genuinely open, and it is not paperwork. The published
accuracy cancellation, the claim that accuracy inflation is minus 0.3 points, does not reproduce
anywhere we can run: on the starter notebook's own configuration the same comparison gives between
plus 13.21 and plus 16.98 points across three readings, and our rebuild of the documented recipe
gives plus 22.8. So the cancellation stands unverified rather than refuted, and the missing piece
is the original arm's own artefacts, which do not exist in the package. Until someone produces
them, the honest statement is that the published figure has no reproduction behind it, and
section 2 of the long write-up says exactly that rather than choosing a number.
