"""The make_splits cell of "OASIS1 starter notebook.ipynb", quoted verbatim.

Attachment on the email from sheethal.bhat@fau.de, subject "FW: Summer internship in FAU
Pattern Recognition Lab - Internship Task", 11 Dec 2026 20:43 +0100, message id
1a266a21d197e56d, part 1, 11,009 bytes, sha256
bf84556255ed98e7878e717d8cd215d8e21c785bac6745b166f818565ac10e0d. The notebook itself is not
redistributed here; this is the one function the claim row depends on.
"""
SEED = 0

from sklearn.model_selection import train_test_split

classes = sorted(df["label_name"].unique())
class_to_idx = {c: i for i, c in enumerate(classes)}
df["y"] = df["label_name"].map(class_to_idx)

def make_splits(df: pd.DataFrame, seed: int = SEED):
    """NAIVE DEFAULT: random split over images. Is this ok? (TODO)"""
    train_val, test = train_test_split(df, test_size=0.15, random_state=seed, stratify=df["y"])
    train, val = train_test_split(train_val, test_size=0.15 / 0.85, random_state=seed, stratify=train_val["y"])
    return train.reset_index(drop=True), val.reset_index(drop=True), test.reset_index(drop=True)

train_df, val_df, test_df = make_splits(df)
print(len(train_df), len(val_df), len(test_df))

# TODO: print how many subjects appear in more than one of train / val / test.
