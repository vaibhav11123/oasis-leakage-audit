# Run one rebuild against the published cells

| cell | published | rebuilt | difference | inside published interval |
| --- | --- | --- | --- | --- |
| slice_random accuracy | 0.772 [0.729, 0.816] | 0.870 [0.836, 0.905] | +0.098 | no |
| slice_random balanced_accuracy | 0.567 [0.515, 0.793] | 0.514 [0.454, 0.724] | -0.053 | no |
| patient_grouped accuracy | 0.775 [0.732, 0.818] | 0.674 [0.625, 0.723] | -0.101 | no |
| patient_grouped balanced_accuracy | 0.285 [0.255, 0.406] | 0.331 [0.297, 0.462] | +0.046 | yes |

McNemar: published 49 vs 50, p = 1.0. Rebuilt 84 vs 16, p = 2.606e-12.

Accuracy inflation: published -0.3 points, rebuilt +19.6 points.
Balanced-accuracy inflation: published 28.2 points, rebuilt +18.3 points.
