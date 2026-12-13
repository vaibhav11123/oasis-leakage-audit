#!/usr/bin/env python3
"""Turn E15's per-slice dump into the sealed probe's input: X = concat(px/255, mean, std), labels
joined on subject from class_by_subject.csv (class_folder definition), series = mpr."""
import numpy as np, pandas as pd
z = np.load("/downloads/feat258_compact-66e2ecd5.npz", allow_pickle=True)
print({k: (z[k].shape, z[k].dtype) for k in z.files})
px = z["px"].astype(np.float32) / 255.0
X = np.concatenate([px, z["mean"][:, None].astype(np.float32), z["std"][:, None].astype(np.float32)], axis=1)
lab = pd.read_csv("/downloads/class_by_subject-2649c6d5.csv")
print(lab.columns.tolist(), len(lab), lab["class_folder"].value_counts().to_dict())
CL = ("Non Demented", "Very mild Dementia", "Mild Dementia", "Moderate Dementia")
m = dict(zip(lab["subject"], lab["class_folder"]))
fold2 = dict(zip(lab["subject"], lab["class_folder"]))
subj = z["subject"].astype(str)
y = np.array([CL.index(m[s]) for s in subj], dtype=np.int64)
print("labels joined", len(y), np.bincount(y).tolist())
np.savez("dump258.npz", X=X, subject=subj, y=y, slice=z["slice"].astype(np.int64),
         series=np.char.add(z["mpr"].astype(str), z["session"].astype(str)))
print("wrote dump258.npz", X.shape, X.dtype)
