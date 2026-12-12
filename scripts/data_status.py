#!/usr/bin/env python3
"""Which experiments have their inputs under the data root, and which do not.

A report, not a check: it never fails the build. It exists so that `make all` can be
honest about what it can and cannot regenerate without the data.

    python3 scripts/data_status.py
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
from oasis_audit.paths import root  # noqa: E402

# directory, what it produces, the inputs it needs, relative to the data root
EXPERIMENTS = [
    ("01_four_cells", "Table 1, Figure 1",
     ["predictions/subject_predictions.csv", "predictions/subject_from_slices.csv",
      "predictions/slice_predictions.csv"]),
    ("02_accuracy_cancellation", "section 2 (no code delivered)",
     []),
    ("03_wrong_label_adoption", "Table 2",
     ["wrong_label/sessions.parquet", "wrong_label/feat"]),
    ("04_smoothing_tolerance", "section 4, the paired tests",
     ["kaggle/Data", "crossover/vol"]),
    ("05_magnitude", "section 4, the failed explanation",
     ["wrong_label/out/scores_crossover.csv", "crossover/vol"]),
    ("06_identity_205_and_audit", "section 5, the identity paragraph",
     ["oasis_release/oasis_cs.xlsx", "oasis_release/disc1"]),
    ("07_dallas", "section 5, the second cohort",
     ["dallas/work/Z.npy", "dallas/feat"]),
    ("08_onharmony", "ON-Harmony tables (not in the paper)",
     ["onharmony/img", "onharmony/feat"]),
    ("09_exposure_control", "section 2, the matched-exposure control (no code delivered)",
     []),
    ("10_age_matched_pair_test", "the matched-pair accounting (no claim row)",
     ["oasis_release/oasis_cs.txt",
      "predictions/oasis_subject_scores_kaggle-9d892b4f.csv"]),
    ("11_official_mlp_rebuild", "section 2, the official-release arm, rebuilt",
     ["oasis_release/oasis_cs.xlsx", "oasis_release/disc1"]),
    ("12_routeA_predictive", "section 4, the pre-registered magnitude test",
     ["oasis_release/disc1", "crossover/vol"]),
    ("13_dallas_rerun", "section 5, the second cohort, re-run",
     ["dallas/ds004856"]),
]


def main():
    print("data root: %s" % root())
    print()
    print("%-28s %-9s %s" % ("experiment", "inputs", "produces"))
    print("-" * 78)
    for name, produces, needs in EXPERIMENTS:
        if not needs:
            status = "n/a"
            note = "no code delivered"
        else:
            have = [p for p in needs if os.path.exists(root(p))]
            status = "ready" if len(have) == len(needs) else ("partial" if have else "missing")
            missing = [p for p in needs if p not in have]
            note = "" if not missing else "first missing: " + missing[0]
        print("%-28s %-9s %s%s" % (name, status, produces, ("" if not note else "  [" + note + "]")))
    print()
    ready = [n for n, _, needs in EXPERIMENTS if needs and all(os.path.exists(root(p)) for p in needs)]
    if ready:
        print("runnable now: " + ", ".join(ready))
    else:
        print("nothing beyond make check and make test can run until an input appears")
    return 0


if __name__ == "__main__":
    sys.exit(main())
