# Seeds and hyperparameters

Taken from SPEC.md, SPEC_T2.md and the code as shipped. Nothing here was chosen by this rerun.

- Shuffled-label control: 25 seeds, 1000 to 1024, in exp_e3.py and in both T2 arms.
  Per seed: balanced binary labels (floor(N/2) zeros, rest ones) permuted over people,
  and a person-level 5-fold split from the same RandomState.
- PCA: random_state 0, svd_solver randomized. 120 components for the T1 space (fitted on
  162 wave-1 rows); 85 for the T2 eight-year arm (86 gallery rows cannot supply 120);
  120 for the T1-fitted space that arm 2 projects into.
- MLP: hidden_layer_sizes (256,), alpha 1e-3, max_iter 800, random_state 0 for the identity
  readouts and random_state = the shuffled-control seed in the control arms.
- Logistic: C 1.0, max_iter 2000. KNN: k=1 and k=5, uniform vote. Centroid: Euclidean.
- Person-level bootstrap for the arm A intervals: np.random.RandomState(7), 2000 resamples.
  Note: SPEC.md says 5000 resamples; exp_e3.py and exp_t2.py as shipped draw 2000. No claim
  row quotes a bootstrap interval from these arms (the claim rows use Clopper-Pearson), so
  this has no effect on D01-D21. Recorded because the code and the spec disagree.
- Clopper-Pearson 95% via scipy.stats.beta.ppf for every rate.
