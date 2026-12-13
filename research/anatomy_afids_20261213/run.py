#!/usr/bin/env python3
"""Recompute the anatomy page's numbers from the four files the run delivered.

Reads the three CSVs under delivered/ and writes outputs/anatomy_summary.json. Every
parameter comes from config.json. No data root is needed: the delivered outputs are the
inputs, which is the point of migrating a delivered run rather than a live one.

What this cannot do is re-derive those CSVs from images. The run's images are gated and its
code was never delivered, so what is pinned here is the run's outputs and the arithmetic
over them, not the run itself.

    python3 research/anatomy_afids_20261213/run.py [--out DIR]
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

# Landmark groups, by the afid numbers in afids_landmark_spread.csv. The names are the
# figure's, which is how the page refers to them.
FRONTAL_HORN = (15, 16)      # R and L LV at AC
TEMPORAL_HORN = (21, 22, 23, 24, 25, 26)   # AL and AM temporal horn, R and L
INDUSIUM = (27, 28)          # R and L indusium griseum origin
COMMISSURES = (1, 2)         # AC, PC


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def r4(x):
    return round(float(x), 4)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(HERE, "outputs"))
    a = ap.parse_args()

    with open(os.path.join(HERE, "config.json"), encoding="utf-8") as fh:
        config = json.load(fh)
    params = config["params"]

    delivered = os.path.join(HERE, "delivered")
    overlap = read_csv(os.path.join(delivered, "afids_overlap.csv"))
    spread = read_csv(os.path.join(delivered, "afids_landmark_spread.csv"))
    shift = {r["subject"]: int(r["shift_indices"])
             for r in read_csv(os.path.join(delivered, "head_placement_shift.csv"))}
    if not (overlap and spread and shift):
        sys.exit("a delivered file is empty; the probe cannot run on it")

    # --- head placement inside the stored slice axis -------------------------------
    x = list(shift.values())
    sd = statistics.stdev(x)
    mean = statistics.mean(x)
    band = params["band_indices"]
    share = lambda t, centre=0.0: 100.0 * sum(1 for v in x if abs(v - centre) >= t) / len(x)

    annotated = [r["oasis_id"] for r in overlap if r["in_export"] == "yes"]
    annotated_present = [s for s in annotated if s in shift]
    other = [v for k, v in shift.items() if k not in set(annotated)]

    placement = {
        "subjects": len(x),
        "mean_indices": r4(mean),
        "sd_indices": r4(sd),
        "range_indices": max(x) - min(x),
        "se_indices": r4(sd / len(x) ** 0.5),
        # The page's 58 and 26 are displacement from zero, which is what the figure's own
        # box says ("58% shifted 9 or more"). The mean-centred shares are carried beside
        # them because P28's wording says "from the cohort mean placement".
        "share_ge9_indices": r4(share(9)),
        "share_ge18_indices": r4(share(18)),
        "share_ge9_from_mean": r4(share(9, mean)),
        "share_ge18_from_mean": r4(share(18, mean)),
        "annotated_with_series": len(annotated_present),
        "annotated_sd": r4(statistics.stdev([shift[s] for s in annotated_present])),
        "other_sd": r4(statistics.stdev(other)),
        "annotated_mean_below_other": r4(
            statistics.mean(other) - statistics.mean([shift[s] for s in annotated_present])),
    }

    # --- landmark geometry and rater agreement -------------------------------------
    by_afid = {int(r["afid"]): r for r in spread}

    def col(group, name):
        return [float(by_afid[i][name]) for i in group]

    landmark = {
        "subjects": int(spread[0]["n_subjects"]),
        "landmarks": len(spread),
        "lv_ac_r_mean": r4(by_afid[15]["mean_dz_mm"]),
        "lv_ac_r_sd": r4(by_afid[15]["sd_dz_mm"]),
        "lv_ac_l_mean": r4(by_afid[16]["mean_dz_mm"]),
        "lv_ac_l_sd": r4(by_afid[16]["sd_dz_mm"]),
        "temporal_sd_min": r4(min(col(TEMPORAL_HORN, "sd_dz_mm"))),
        "temporal_sd_max": r4(max(col(TEMPORAL_HORN, "sd_dz_mm"))),
        "interrater": {
            "commissures": r4(max(col(COMMISSURES, "interrater_median_mm"))),
            "frontal_horn_min": r4(min(col(FRONTAL_HORN, "interrater_median_mm"))),
            "frontal_horn_max": r4(max(col(FRONTAL_HORN, "interrater_median_mm"))),
            "temporal_min": r4(min(col(TEMPORAL_HORN, "interrater_median_mm"))),
            "temporal_max": r4(max(col(TEMPORAL_HORN, "interrater_median_mm"))),
            "indusium_min": r4(min(col(INDUSIUM, "interrater_median_mm"))),
            "indusium_max": r4(max(col(INDUSIUM, "interrater_median_mm"))),
        },
    }

    # --- the band arithmetic --------------------------------------------------------
    tree_band = params["tree_band_indices"]
    bands = {
        "band_18_in_sd": r4(band / sd),
        "sd_in_8_index_bands": r4(sd / tree_band),
        "quadrature_sd": r4((sd ** 2 + landmark["lv_ac_r_sd"] ** 2) ** 0.5),
    }
    quoted = {
        "low": params["quoted_spread_low"],
        "high": params["quoted_spread_high"],
        "sd_low": r4(params["quoted_spread_low"] / sd),
        "sd_high": r4(params["quoted_spread_high"] / sd),
    }

    # --- overlap with the export, and the cohort arithmetic -------------------------
    in_export = [r for r in overlap if r["in_export"] == "yes"]
    cohort = params["cohort_subjects"]
    record = {
        "afids_subjects": len(overlap),
        "in_export": len(in_export),
        "absent": len(overlap) - len(in_export),
        "very_mild_in_export": sum(1 for r in in_export if r["export_class"] != "Non Demented"),
        "mmse_30_all": sum(1 for r in overlap if r["mmse"] == "30"),
    }
    series = {
        "subjects": cohort,
        "complete_series": len(shift),
        "incomplete_series": cohort - len(shift),
        # Five of the annotated subjects are among the incomplete ones. This is what makes
        # P37's "none of them annotated" clause fail; the probe reports the count rather
        # than smoothing it over.
        "annotated_incomplete": len(annotated) - len(annotated_present),
    }

    summary = {
        "placement": placement,
        "landmark": landmark,
        "bands": bands,
        "quoted_p19": quoted,
        "overlap": record,
        "series": series,
        "params": {"band_indices": band, "tree_band_indices": tree_band,
                   "peak_index": params["peak_index"]},
    }

    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, "anatomy_summary.json")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(summary, fh, indent=1, sort_keys=True)
        fh.write("\n")
    print("wrote %s" % path)
    print("placement SD %s over %d subjects; shares %s and %s"
          % (placement["sd_indices"], placement["subjects"],
             placement["share_ge9_indices"], placement["share_ge18_indices"]))
    print("P37 check: %d of the %d annotated subjects are among the %d without a complete "
          "series" % (series["annotated_incomplete"], len(annotated),
                      series["incomplete_series"]))


if __name__ == "__main__":
    main()
