# 04 Identity: a shuffled label still predicts the person

**Produces:** the identity result the record reports in section 5. On the 20 reliability
people of the release, subject level, masked brain-only features: 1-NN 1.000, a 32-unit MLP
1.000, logistic 0.758 and nearest centroid 0.700 against chance 0.500, with the two controls
that make it credible (the same people withheld from training, 0.46 to 0.48; the same people
present carrying another person's label, 0.49 to 0.51), and the declared sweep over the four
design choices the original run left undocumented.

**Run:** `python3 identity_2afc.py` for the reconstruction of the original protocol,
`python3 identity_sweep.py` for the declared sweep, `python3 experiment.py` for the protocol on
the documented panel, `python3 feat_nifti.py` for the feature chain. `regenerate.sh` runs them
in order. `README_RUN.md` is the run's own account, shipped unedited.

**Read this before quoting a number from here:** `identity_2afc.py` is a *reconstruction* of
`identity_cross_session_2026-12-12`, whose code was never delivered. Its docstring declares the
reading it fixes, before the run. A number from this directory is a reconstruction of that
protocol, not the protocol itself, and the record says so where the identity result appears.

**Not shipped:** the volumes (OASIS-1 is under a data use agreement: no images, no
subject-level rows) and the per-subject outputs the run wrote under `out/`. The code and the
manifest ship; the data does not.
