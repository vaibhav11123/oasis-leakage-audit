#!/usr/bin/env python3
"""Check research/split_replay_20261213 against its spec."""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from probe_lib import run_verify  # noqa: E402

ZIP_SHA = "441c77909d9d6c791bd9e7098786f0dcdac8a744498727763e1c3ecec5c9b3d0"


def two_splits_one_population(probe_dir, config):
    """The replay's point is that one population gives two overlaps."""
    d = json.load(open(os.path.join(probe_dir, "outputs", "split_replay.json"), encoding="utf-8"))
    if d["patient_grouped_max_subjects_shared_with_training"] != 0:
        raise ValueError("the patient-grouped split now shares subjects with training")
    if d["slice_random_max_subjects_shared_with_training"] != d["subjects"]:
        raise ValueError("the image-level split no longer shares every subject with training")
    if d["input_zip_sha256"] != ZIP_SHA:
        raise ValueError("the input zip hash is not the pinned export")
    if sum(d["patient_grouped_subjects_per_fold"].values()) != d["subjects"]:
        raise ValueError("the per-fold subject counts do not add up to the subject count")
    return "overlaps 0 and %d on one population" % d["subjects"]


EXTRA = [("one population, two overlaps", two_splits_one_population)]


if __name__ == "__main__":
    sys.exit(run_verify(HERE, EXTRA))
