# The GPU run

The reported CNN run is fitted on the authorised Kaggle account (`vaibhavsurendrasingh154`) and
scored on this box from its saved predictions. This folder is what makes that a small, checkable
job rather than a session of manual work.

## Why the notebook uploads code only

The account is not phone-verified, so a kernel there runs with internet off: no clone, no pip. The
public OASIS export is already a Kaggle dataset (`ninadaithal/imagesoasis`), and an attached dataset
mounts without internet, so the kernel attaches two inputs and downloads nothing:

1. `cnn_fresh_code`, a dataset built from this repository's
   `experiments/16_cnn_reconstruction_sweep/code/` plus `kernel_run.py`, about 60 kB;
2. `ninadaithal/imagesoasis`, the export itself.

The 22,672-slice 64x64 array is then built inside the kernel by the repository's own prep step,
which takes about twenty seconds on CPU, so nothing patient-derived is uploaded anywhere.

## Steps

1. Build the code dataset: zip `experiments/16_cnn_reconstruction_sweep/code/` and this file, with
   a `dataset-metadata.json` naming the dataset `cnn_fresh_code`.
2. Upload it to the account, private.
3. New notebook, add both datasets, accelerator GPU T4 x2, internet off, and run
   `python3 /kaggle/input/cnn_fresh_code/kernel_run.py --inputs /kaggle/input --out /kaggle/working`.
4. The script verifies the export hash, prepares, asserts the splits, fits both arms and all five
   folds, writes `predictions.sha256`, records the GPU name, torch and CUDA versions, and bundles
   `/kaggle/working/cnn_fresh_gpu_run.zip`.
5. Download the bundle, unzip it into a fresh directory on this box, and run
   `python3 research/cnn_fresh_20261215/run.py --stage score --work <dir> --out results/table.json`.
   That is the milestone: the same saved predictions scored twice, once inside the kernel and once
   from a clean directory here.

## The trade to state plainly

On this box a fold is about twenty seconds of training and the whole run is minutes. On Kaggle the
same work is dominated by kernel start, dataset mount and bundle download, and it carries the risk
that the account's unverified state blocks a dataset upload. The GPU run is being done because the
reviewer asked for it to be the reported one, not because the CPU cannot do it.
