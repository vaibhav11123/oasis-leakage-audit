# Declared seed sweep: population full, 16-32-64, 3 epochs

| seed | random acc | random bal | grouped acc | grouped bal | McNemar | inflation acc | inflation bal |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1234 | 0.870 | 0.514 | 0.674 | 0.331 | 84 vs 16 | +19.6 | +18.3 |
| 20261212 | 0.824 | 0.397 | 0.683 | 0.380 | 78 vs 29 | +14.1 | +1.7 |
| 7 | 0.824 | 0.435 | 0.637 | 0.343 | 78 vs 13 | +18.7 | +9.2 |
| 4242 | 0.839 | 0.476 | 0.579 | 0.357 | 97 vs 7 | +25.9 | +11.8 |
| 9001 | 0.865 | 0.541 | 0.671 | 0.372 | 80 vs 13 | +19.3 | +16.8 |

| quantity | min | mean | max | sd |
| --- | --- | --- | --- | --- |
| random_accuracy | 0.8242 | 0.8444 | 0.8703 | 0.022 |
| random_balanced_accuracy | 0.3970 | 0.4725 | 0.5408 | 0.0581 |
| grouped_accuracy | 0.5793 | 0.6490 | 0.6830 | 0.0428 |
| grouped_balanced_accuracy | 0.3312 | 0.3568 | 0.3803 | 0.0203 |
| inflation_accuracy | 0.1412 | 0.1954 | 0.2593 | 0.0421 |
| inflation_balanced_accuracy | 0.0167 | 0.1157 | 0.1828 | 0.0664 |

Published: random 0.772 / 0.567; grouped 0.775 / 0.285; McNemar 49 vs 50 at p = 1.0; inflation -0.3 pts accuracy, +28.2 pts balanced accuracy.
