> **Status: historical / maintainer notes.** Not the FAU 3-page argument; see [docs/submission.pdf](submission.pdf) and the root [README](../README.md).

# Handover

The deliverable is three documents in `docs/` and the repository that produces them: the long
copy at 22 pages, the short copy at 14, and the submission copy at 3, which is the one written to
her page limit and the one to send. The head is the commit that carries this note, and `git log -1` in a clone gives it: a file
cannot name the commit that contains it, so this note does not try. The bundle shipped with it is
cut from that commit, `git clone` of it runs `make check` and `make test` clean, and nothing has
been pushed: the remote is untouched and visibility
is as it was. Pushing the repository and making it public are his decision and are due on the 16th;
until then the work sits here, complete and reproducible, with the AI-use note at
`docs/ai-use.md` naming six cases where the tool was wrong.

`docs/WORK.md` is the brief for someone arriving cold: the question, the answer, the map of the
repository, every line of work with its status, the four findings that changed the documents, how
to reproduce a number, what is not known, and two reading orders.

`research/research-map-20261213.pdf` is the working research map and method document, kept as
delivered as the record of how the work was organised. Its first page carries a notice saying so,
and that the body behind it is unaltered. It is superseded by the long copy and the submission
copy wherever the two disagree, and it carries claims since withdrawn, including the historical
retrieval figure and the pre-258-feature framing: read those two, not this one.

One step stands between this repository and a push, and it is not the push itself: the clone's
`origin` is a bundle file on disk, `/downloads/prov-closure-final-d50c0cb9.bundle`, not a GitHub
remote, and no GitHub remote is configured at all. A real remote has to be added and the branch
pushed to it before anything can be visible to anyone; that is separate from the decision to make
the repository public.

One question in the science is still genuinely open, and it is not paperwork. The published
accuracy cancellation, the claim that accuracy inflation is minus 0.3 points, does not reproduce
anywhere we can run: on her own notebook configuration the same comparison gives between plus 13.21 and plus 16.98
points across three readings, and our rebuild of the documented recipe gives plus 22.8. So the cancellation stands unverified
rather than refuted, and the missing piece is the original arm's own artefacts, which do not exist
in the package. Until someone produces them, the honest statement is that the published figure has
no reproduction behind it, and section 2 says exactly that rather than choosing a number.
