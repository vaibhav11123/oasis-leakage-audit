Code for the pre-registration, not for the paper.

check_preregistration_numbers.py
  Produces: no result in the paper. It reproduces the arithmetic and the panel counts
  inside the frozen pre-registration, so that document can be checked against the
  public release rather than trusted. Two groups of numbers:
    - Dallas panel counts in section 5 and Appendix A: 464 participants, 253 aged 60+
      at wave 1, 162 with a wave-2 MRI age, and among those 162 exactly 88 with a
      wave-3 MRI age and exactly those 88 holding a wave-3 T1w, which is the panel.
      A wider count of 91 exists over all people aged 60+ at wave 1; the three extra
      people have no wave-2 session. Also: sex balance 57 female and 34 male among the
      91, 104 and 58 among the 162, MMSE 26 to 30 at wave 1, age 60 to 88, mean gaps
      3.83 and 8.42 years. Appendix C of the document is withdrawn by Appendix D; this
      script follows Appendix D.
    - The tolerance table in section 7, from half-width(N) = 0.06 * sqrt(58 / N):
      0.06 at 58, 0.0487 at 88 rounded to 0.05, 0.0974 at 22 rounded to 0.10, 0.0193 at
      562 rounded to 0.02.
  Needs: ds004856 participants.tsv, which is not redistributed. Obtain it from
  https://s3.amazonaws.com/openneuro.org/ds004856/participants.tsv (CC0, dataset DOI
  10.18112/openneuro.ds004856.v1.3.0). With --check-files it also lists the public
  bucket, so it needs network access to s3.amazonaws.com.

Nothing else was written by this task. The pre-registration was drafted, hashed and
appended to a Google Doc; the only executable artefacts are this script and the hash
commands below, which a reader can run against the two .md files to check the freeze:

  sha256sum pre-registration-dallas-magnitude-2026-12-12.md
    expected 209c30c27101fc220f7bc3749456ed55cca1d0fc73a74004d160ea43d24ac145
  sha256sum appendix-a-d1-decision-2026-12-12.md
    expected f9034ac17ab85c0e9a8e3c295f2404b3e30a594e9e8bdb2ebb2337dbdddcfc1b
  sha256sum appendix-b-relabelled-run-spec-2026-12-12.md
    expected 416cd31d5fc530c0ebbdd06292dcc3077ee8f6036ef7a5abeb1a7b00d1668a8e
  sha256sum appendix-c-panel-count-correction-2026-12-12.md
    expected 487a9b62e22c679a398c8cc3613dcd7bb208b06a1caa288ec8316d7b4c9d7042
    (withdrawn by Appendix D: kept for the record, not as guidance)
  sha256sum appendix-d-panel-count-retraction-2026-12-12.md
    expected 48fda1a48c0df29e29cca04ceb59e5d7577442004646f02bda687c27f198c1e6

No data, derived arrays, volumes or predictions are included, by instruction.
