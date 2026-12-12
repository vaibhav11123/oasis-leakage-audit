# Every declared combination, every aggregation

Published: random 0.772 [0.729, 0.816] / 0.567 [0.515, 0.793]; grouped 0.775 [0.732, 0.818] / 0.285 [0.255, 0.406]; McNemar 49 vs 50 at p = 1.0; inflation -0.3 pts accuracy, +28.2 pts balanced accuracy.

| factor | pop | seed | epochs | capacity | aggregation | random acc | random bal | grouped acc | grouped bal | inflation acc | inflation bal | McNemar |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| epochs | full | 1234 | 1 | 16-32-64 | mean_softmax | 0.807 | 0.334 | 0.700 | 0.319 | +10.7 | +1.5 | 51 vs 14 |
| epochs | full | 1234 | 1 | 16-32-64 | majority_vote | 0.787 | 0.297 | 0.697 | 0.318 | +8.9 | -2.1 | 50 vs 19 |
| epochs | full | 1234 | 1 | 16-32-64 | mean_logits | 0.807 | 0.344 | 0.695 | 0.318 | +11.2 | +2.6 | 54 vs 15 |
| epochs | full | 1234 | 2 | 16-32-64 | mean_softmax | 0.795 | 0.422 | 0.723 | 0.379 | +7.2 | +4.3 | 45 vs 20 |
| epochs | full | 1234 | 2 | 16-32-64 | majority_vote | 0.772 | 0.418 | 0.718 | 0.374 | +5.5 | +4.4 | 45 vs 26 |
| epochs | full | 1234 | 2 | 16-32-64 | mean_logits | 0.752 | 0.421 | 0.721 | 0.375 | +3.2 | +4.6 | 34 vs 23 |
| epochs | full | 1234 | 3 | 16-32-64 | mean_softmax | 0.870 | 0.514 | 0.674 | 0.331 | +19.6 | +18.3 | 84 vs 16 |
| epochs | full | 1234 | 3 | 16-32-64 | majority_vote | 0.870 | 0.525 | 0.674 | 0.328 | +19.6 | +19.7 | 86 vs 18 |
| epochs | full | 1234 | 3 | 16-32-64 | mean_logits | 0.870 | 0.468 | 0.671 | 0.330 | +19.9 | +13.7 | 81 vs 12 |
| epochs | full | 1234 | 5 | 16-32-64 | mean_softmax | 0.830 | 0.484 | 0.452 | 0.345 | +37.8 | +13.9 | 176 vs 45 |
| epochs | full | 1234 | 5 | 16-32-64 | majority_vote | 0.830 | 0.492 | 0.461 | 0.348 | +36.9 | +14.4 | 174 vs 46 |
| epochs | full | 1234 | 5 | 16-32-64 | mean_logits | 0.899 | 0.577 | 0.455 | 0.349 | +44.4 | +22.7 | 177 vs 23 |
| capacity | full | 1234 | 3 | 16-32-64 | mean_softmax | 0.870 | 0.514 | 0.674 | 0.331 | +19.6 | +18.3 | 84 vs 16 |
| capacity | full | 1234 | 3 | 16-32-64 | majority_vote | 0.870 | 0.525 | 0.674 | 0.328 | +19.6 | +19.7 | 86 vs 18 |
| capacity | full | 1234 | 3 | 16-32-64 | mean_logits | 0.870 | 0.468 | 0.671 | 0.330 | +19.9 | +13.7 | 81 vs 12 |
| capacity | full | 1234 | 3 | 32-64-128 | mean_softmax | 0.813 | 0.507 | 0.473 | 0.355 | +34.0 | +15.2 | 162 vs 44 |
| capacity | full | 1234 | 3 | 32-64-128 | majority_vote | 0.807 | 0.505 | 0.458 | 0.347 | +34.9 | +15.9 | 163 vs 42 |
| capacity | full | 1234 | 3 | 32-64-128 | mean_logits | 0.795 | 0.537 | 0.464 | 0.341 | +33.1 | +19.6 | 155 vs 40 |
| capacity | full | 1234 | 3 | 16-32-64-128 | mean_softmax | 0.882 | 0.595 | 0.432 | 0.310 | +45.0 | +28.6 | 165 vs 9 |
| capacity | full | 1234 | 3 | 16-32-64-128 | majority_vote | 0.859 | 0.564 | 0.432 | 0.310 | +42.6 | +25.5 | 158 vs 10 |
| capacity | full | 1234 | 3 | 16-32-64-128 | mean_logits | 0.919 | 0.651 | 0.432 | 0.310 | +48.7 | +34.2 | 173 vs 4 |
| seed | full | 1234 | 3 | 16-32-64 | mean_softmax | 0.870 | 0.514 | 0.674 | 0.331 | +19.6 | +18.3 | 84 vs 16 |
| seed | full | 1234 | 3 | 16-32-64 | majority_vote | 0.870 | 0.525 | 0.674 | 0.328 | +19.6 | +19.7 | 86 vs 18 |
| seed | full | 1234 | 3 | 16-32-64 | mean_logits | 0.870 | 0.468 | 0.671 | 0.330 | +19.9 | +13.7 | 81 vs 12 |
| seed | full | 20261212 | 3 | 16-32-64 | mean_softmax | 0.824 | 0.397 | 0.683 | 0.380 | +14.1 | +1.7 | 78 vs 29 |
| seed | full | 20261212 | 3 | 16-32-64 | majority_vote | 0.801 | 0.332 | 0.677 | 0.372 | +12.4 | -4.0 | 75 vs 32 |
| seed | full | 20261212 | 3 | 16-32-64 | mean_logits | 0.839 | 0.454 | 0.680 | 0.379 | +15.8 | +7.4 | 81 vs 26 |
| seed | full | 7 | 3 | 16-32-64 | mean_softmax | 0.824 | 0.435 | 0.637 | 0.343 | +18.7 | +9.2 | 78 vs 13 |
| seed | full | 7 | 3 | 16-32-64 | majority_vote | 0.836 | 0.439 | 0.634 | 0.345 | +20.2 | +9.4 | 83 vs 13 |
| seed | full | 7 | 3 | 16-32-64 | mean_logits | 0.807 | 0.439 | 0.637 | 0.343 | +17.0 | +9.7 | 75 vs 16 |
| seed | full | 4242 | 3 | 16-32-64 | mean_softmax | 0.839 | 0.476 | 0.579 | 0.357 | +25.9 | +11.8 | 97 vs 7 |
| seed | full | 4242 | 3 | 16-32-64 | majority_vote | 0.824 | 0.460 | 0.576 | 0.356 | +24.8 | +10.4 | 95 vs 9 |
| seed | full | 4242 | 3 | 16-32-64 | mean_logits | 0.827 | 0.464 | 0.571 | 0.355 | +25.7 | +11.0 | 95 vs 6 |
| seed | full | 9001 | 3 | 16-32-64 | mean_softmax | 0.865 | 0.541 | 0.671 | 0.372 | +19.3 | +16.8 | 80 vs 13 |
| seed | full | 9001 | 3 | 16-32-64 | majority_vote | 0.859 | 0.503 | 0.677 | 0.385 | +18.2 | +11.8 | 79 vs 16 |
| seed | full | 9001 | 3 | 16-32-64 | mean_logits | 0.856 | 0.573 | 0.674 | 0.377 | +18.1 | +19.6 | 73 vs 10 |
| population | sample | 1234 | 3 | 16-32-64 | mean_softmax | 0.867 | 0.536 | 0.674 | 0.331 | +19.3 | +20.5 | 82 vs 15 |
| population | sample | 1234 | 3 | 16-32-64 | majority_vote | 0.862 | 0.531 | 0.674 | 0.328 | +18.7 | +20.3 | 81 vs 16 |
| population | sample | 1234 | 3 | 16-32-64 | mean_logits | 0.865 | 0.550 | 0.671 | 0.330 | +19.3 | +22.0 | 85 vs 18 |
| population | sample | 20261212 | 3 | 16-32-64 | mean_softmax | 0.798 | 0.403 | 0.683 | 0.380 | +11.5 | +2.3 | 78 vs 38 |
| population | sample | 20261212 | 3 | 16-32-64 | majority_vote | 0.792 | 0.368 | 0.677 | 0.372 | +11.5 | -0.4 | 78 vs 38 |
| population | sample | 20261212 | 3 | 16-32-64 | mean_logits | 0.790 | 0.356 | 0.680 | 0.379 | +10.9 | -2.3 | 79 vs 41 |
| population | sample | 7 | 3 | 16-32-64 | mean_softmax | 0.859 | 0.568 | 0.637 | 0.343 | +22.2 | +22.5 | 94 vs 17 |
| population | sample | 7 | 3 | 16-32-64 | majority_vote | 0.870 | 0.604 | 0.634 | 0.345 | +23.6 | +25.9 | 99 vs 17 |
| population | sample | 7 | 3 | 16-32-64 | mean_logits | 0.839 | 0.524 | 0.637 | 0.343 | +20.2 | +18.1 | 86 vs 16 |
| population | sample | 4242 | 3 | 16-32-64 | mean_softmax | 0.798 | 0.524 | 0.579 | 0.357 | +21.9 | +16.7 | 106 vs 30 |
| population | sample | 4242 | 3 | 16-32-64 | majority_vote | 0.798 | 0.545 | 0.576 | 0.356 | +22.2 | +18.9 | 104 vs 27 |
| population | sample | 4242 | 3 | 16-32-64 | mean_logits | 0.836 | 0.559 | 0.571 | 0.355 | +26.5 | +20.5 | 113 vs 21 |
| population | sample | 9001 | 3 | 16-32-64 | mean_softmax | 0.844 | 0.546 | 0.671 | 0.372 | +17.3 | +17.4 | 80 vs 20 |
| population | sample | 9001 | 3 | 16-32-64 | majority_vote | 0.816 | 0.548 | 0.677 | 0.385 | +13.8 | +16.2 | 70 vs 22 |
| population | sample | 9001 | 3 | 16-32-64 | mean_logits | 0.856 | 0.516 | 0.674 | 0.377 | +18.1 | +13.9 | 77 vs 14 |
