# Run one rebuild against the published cells

| cell | published | rebuilt | difference | inside published interval |
| --- | --- | --- | --- | --- |
| slice_random accuracy | 0.772 [0.729, 0.816] | 0.859 [0.824, 0.896] | +0.087 | no |
| slice_random balanced_accuracy | 0.567 [0.515, 0.793] | 0.489 [0.432, 0.694] | -0.078 | no |
| patient_grouped accuracy | 0.775 [0.732, 0.818] | 0.631 [0.579, 0.683] | -0.144 | no |
| patient_grouped balanced_accuracy | 0.285 [0.255, 0.406] | 0.327 [0.294, 0.458] | +0.042 | yes |

McNemar: published 49 vs 50, p = 1.0. Rebuilt 105 vs 26, p = 1.882e-12.

Accuracy inflation: published -0.3 points, rebuilt +22.8 points.
Balanced-accuracy inflation: published 28.2 points, rebuilt +16.2 points.
