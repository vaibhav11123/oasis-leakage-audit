# The same recipe on every host and device tried

One row per run. Same code, same frame (`dcbaab19d29ee586e6c7d17984e013822ddeac7152ba5e3debe666c04acfb743`), same seeds, same folds, same collector. The arrays differ run to run, which is why the paper quotes the range across runs and not one host's point estimate.

| run | host | device | ms/batch | slice-random acc | slice-random bal | patient-grouped acc | patient-grouped bal | acc gap (pts) | bal gap (pts) | McNemar slice-only vs grouped-only | p | recalls, slice-random ND/VM/Mi/Mo | recalls, grouped ND/VM/Mi/Mo | `probs_random_0` sha256 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| dec14-host | 14 December host | cpu | not recorded | 0.8703 | 0.5140 | 0.6744 | 0.3312 | +19.59 | +18.28 | 84 vs 16 | 2.61e-12 | 0.9887/0.4483/0.6190/0.0000 | 0.7556/0.5690/0.0000/0.0000 | `65ce56ec2848d459` |
| kaggle-cpu-20261215 | Kaggle, iitd28 account, CPU | cpu | 195.0 | 0.8703 | 0.5140 | 0.6744 | 0.3312 | +19.59 | +18.28 | 84 vs 16 | 2.61e-12 | 0.9887/0.4483/0.6190/0.0000 | 0.7556/0.5690/0.0000/0.0000 | `e09402c6b65f9668` |
| kaggle-cuda-20261215 | Kaggle, iitd28 account, T4 x2 | cuda | 13.2 | 0.8876 | 0.5997 | 0.6715 | 0.3336 | +21.61 | +26.61 | 89 vs 14 | 1.6e-14 | 0.9474/0.6897/0.7619/0.0000 | 0.7481/0.5862/0.0000/0.0000 | `b4f2032c110bdce5` |
| local-cpu-20261215 | local Linux box (one core, this repository) | cpu | 67.1 | 0.8588 | 0.4892 | 0.6311 | 0.3272 | +22.77 | +16.20 | 105 vs 26 | 1.88e-12 | 0.9887/0.3966/0.5714/0.0000 | 0.6880/0.6207/0.0000/0.0000 | `a6243b321eecee8d` |

Across these runs the slice-random minus patient-grouped accuracy gap is between 19.59 and 22.77 points, and the balanced-accuracy gap between 16.20 and 26.61 points; every run leaks in the same direction. The slice-random accuracy ranges from 0.8588 to 0.8876. 4 distinct arrays came out of 4 runs.
