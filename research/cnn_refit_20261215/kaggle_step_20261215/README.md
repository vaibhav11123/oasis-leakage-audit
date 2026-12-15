# The step run on Kaggle, 15 December 2026

One version of the step notebook, `cnn-refit-20261215-step-random-fold-0-frame` version 9 on the iitd28
account, fitting `random` fold 0 with the device set to cuda. Pulled from `/kaggle/working/step/` and
hashed here; `run.log` is the notebook's own log, `step_record.json` what the notebook wrote beside the
array.

| what | value |
| --- | --- |
| device line | torch 2.11.0+cu130, cuda build 13.0, cuda available True, devices 2, fit device cuda |
| frame check | rows 22672, subjects 347, frame_sha256 dcbaab19d29ee586e6c7d17984e013822ddeac7152ba5e3debe666c04acfb743 |
| fit | 11 s, 854 batches, 13.2 ms/batch (CPU on the same fold: 57 s, 67.1 ms/batch) |
| end to end | 25.9 s |
| probs_random_0.npz | b9c932a9017f508c2093f12a650d669be6d55c293e5ace7e50c4f87e9fe78cb8 |
| CPU array for the same fold | a6243b321eecee8deae55b413988d58aa2eab6ca776ac8e309e3aa4efe93a24f |

The arrays differ while the frame, the code, the seeds and the fold are identical, so a GPU fit is a
different computation from a CPU fit and its numbers are not interchangeable with the CPU numbers this
audit quotes. Recorded as the device finding; no number in the paper changes on the strength of it.
