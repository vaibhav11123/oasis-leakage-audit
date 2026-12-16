# cnn_refit_20261215: spec

This directory is a deployment route, not a probe: it holds the notebook that runs the refit on Kaggle
and the spec it is held to. It carries no numbers of its own, so it sits outside `research/` where every
folder is expected to ship a runnable runner and a verifier.

**Question.** The CNN arm's numbers are the ones the audit's headline leans on, and the run that produced
them cannot be replayed from anything shipped. Can the arm be refitted on the verified export, on a
machine with a GPU, so that its artefacts are retrievable and its numbers replay from outside?

**Route.** A new version of `notebookab8fa5af0c` on the iitd28 account, chosen from evidence: of the four
notebooks on that account it is the only one with the OASIS export already mounted (version 2 of 2, 58m 41s
on T4 x2). `ch3-collectives` is TPU v5e-8 with no OASIS input, and `notebook22d3306e97` and
`notebook46f2751d06` are empty.

**Inputs.** The export at sha256 `441c7790`, verified by hash inside the notebook and never by filename.
The repository code travels **inside the notebook**: seven files, 32,202 bytes, at commit `496daec`, each
written by its own cell and each asserting the SHA-256 the repository holds for it, with one more cell
checking all seven before anything runs. The code dataset route was abandoned because a write-capable
credential is not available; inlining removes the upload entirely and is verified locally, byte for byte,
against the committed files.

**Run.** The repository's own runner, `research/cnn_arm_rerun_20261214/run.py --stage all`, unmodified, so
the refit is the documented recipe rather than a new one.

**Evidence.** `replay verified` requires two things and the notebook only produces the first: a bundle with
a manifest, and a retrieval plus replay from an empty directory outside the notebook. Until that second
step happens, the run is a completed notebook, which is not evidence.
