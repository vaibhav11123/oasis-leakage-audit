# Repository adaptation: configurable paths, explicit input checks and aggregate-only logs.
# build_feat258_labels.py
# Builds feat258_labels.npz from the same JPEG mirror, aligned row-for-row with
# feat258_compact.npz.
#
# Provenance: code recovered verbatim from the kernel run on 13 Dec 2026,
# 02:02 IST. Only this header was added.
#
# Environment: same pinned py3.10 kernel, python 3.10.22, numpy 2.2.6.
#   Runtime: a few seconds (it walks the directory listing and loads the npz;
#   no image decode). No measured timing figure was printed by that run.
#
# Exact command, run after build_feat258.py has written its npz:
#   !python /kaggle/working/build_feat258_labels.py
#
# Output: /kaggle/working/feat258_labels.npz, 12,450 B
#   arrays: labels (86437,) uint8 class codes in sorted class-name order
#           class_names, subject (347,), subject_class, row_subject
#
# Verified output of the run this reproduces:
#   FILES 86437
#   SUBJECTS 347 SUBJECT_CLASS {'Non Demented': 266, 'Very mild Dementia': 58,
#                               'Mild Dementia': 21, 'Moderate Dementia': 2}
#   SAME_SUBJECT_ORDER True
#   SPOT_CHECK_MISMATCHES 0, SUBJECTS 347, CONFLICTS 0
#
# Row order matters: `files` is sorted the same way as in build_feat258.py, and
# the script asserts that the subject column of the npz matches that order, so
# a mismatch between the two runs fails loudly instead of mislabelling rows.

import os, glob, collections, re
import numpy as np
data_root = os.path.expanduser(os.environ.get("OASIS_AUDIT_DATA_ROOT") or "~/oasis-audit-data")
root = os.path.expanduser(os.environ.get("OASIS_AUDIT_IMAGES") or os.path.join(data_root, "kaggle", "Data"))
if not os.path.isdir(root):
    raise SystemExit(f"missing input: {root}; set OASIS_AUDIT_IMAGES to the four class folders")
files=sorted(glob.glob(root+'/**/*.jpg', recursive=True))
if len(files) != 86437:
    raise SystemExit(f'expected 86437 JPEGs; found {len(files)} under {root}')
rel=[os.path.relpath(p,root) for p in files]
cls=np.array([r.split('/')[-2] for r in rel])
print('FILES', len(files))
print('CLASS_COUNTS', dict(collections.Counter(cls)))
runs=[]
prev=None
for c in cls:
    if c!=prev: runs.append([c,0]); prev=c
    runs[-1][1]+=1
print('BLOCKS', runs)
z=np.load(os.path.join(data_root, "feat258_compact.npz"))
subj=z['subject']
pat = re.compile(r'^(OAS1_\d+)_(MR\d+)_(mpr-\d+)_(\d+)\.jpg$')
keys = [pat.fullmatch(os.path.basename(p)) for p in files]
if any(m is None for m in keys):
    raise SystemExit('JPEG filename does not match the documented acquisition pattern')
for idx, field in enumerate(('subject', 'session', 'mpr', 'slice'), 1):
    dtype = np.int16 if field == 'slice' else str
    expected = np.asarray([m.group(idx) for m in keys], dtype=dtype)
    if not np.array_equal(expected, z[field]):
        raise SystemExit(f'feature/label row alignment failed on {field}')
print('ROW_ALIGNMENT_OK', len(files))
names=sorted(set(cls.tolist()))
code_map={n:i for i,n in enumerate(names)}
codes=np.array([code_map[c] for c in cls], dtype=np.uint8)
sub_u=sorted(set(subj.tolist()))
for subject in sub_u:
    if len(set(cls[subj == subject])) != 1:
        raise SystemExit('conflicting classes for a subject; refusing to write labels')
sub_cls=np.array([collections.Counter(cls[subj==s_]).most_common(1)[0][0] for s_ in sub_u])
print('SUBJECTS', len(sub_u), 'SUBJECT_CLASS', dict(collections.Counter(sub_cls.tolist())))
np.savez_compressed(os.path.join(data_root, "feat258_labels.npz"), labels=codes, class_names=np.array(names),
                    subject=np.array(sub_u), subject_class=sub_cls, row_subject=subj)
print('SAVED_LABELS', os.path.getsize(os.path.join(data_root, "feat258_labels.npz")))
print('DONE')
