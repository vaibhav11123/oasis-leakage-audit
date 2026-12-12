#!/usr/bin/env python3
"""RECONSTRUCTION (notebook): the wrong-model cost, five recipes under two schemes.

Written 2026-12-13 for a result whose original code was never delivered. It is a
re-implementation on a different feature instrument, not the code that ran, and it
prints the document's numbers beside its own.

The result it reconstructs, from RESULTS_TO_CODE.md:

    Does the split change which model you pick
    five recipes under two validation schemes, 243 development and 104 test subjects

The document's numbers, as given for this script rather than remembered:

    accuracy        image-random picks 1-NN, validating at 1.0000, margin 0.0446
                    grouped picks the MLP at 0.7867, margin 0.0165
                    untouched test 0.7628 against 0.7821
    balanced acc.   image-random picks 1-NN again, grouped picks nearest centroid
                    at 0.4013, test 0.2711 against 0.4068, difference
                    -0.1357 [-0.159, -0.096]

The design, which is the document's and not a choice made here: 347 subjects split
into 243 development and 104 untouched test, group-disjoint by construction, three
independent draws. On development only, all five recipes run under each validation
scheme; the winner is retrained on all development data and scored once on the
untouched subjects.

What is this script's own: the features. The document's recipes ran on the arm's own
embeddings, which are not shipped. This runs on 16x16 grayscale pixels, which is the
cheapest honest stand-in and is labelled as one.

    export OASIS_AUDIT_DATA_ROOT=/path/to/oasis-audit-data
    python3 experiments/21_reconstructions/nb_five_recipes.py --draws 3

CPU only, no internet, and it keeps itself inside --max-minutes by stopping between
fits and saying which draws it completed.
"""
from __future__ import annotations

import argparse
import time

import numpy as np
import pandas as pd
from sklearn.linear_model import SGDClassifier
from sklearn.metrics import accuracy_score
from sklearn.neighbors import KNeighborsClassifier, NearestCentroid
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler

import notebook_common as C

DOC = {
    "accuracy": {"image_random_pick": "1-NN at 1.0000", "grouped_pick": "MLP at 0.7867",
                 "test": (0.7628, 0.7821)},
    "balanced_accuracy": {"image_random_pick": "1-NN", "grouped_pick": "nearest centroid at 0.4013",
                          "test": (0.2711, 0.4068), "difference": (-0.1357, -0.159, -0.096)},
}

RECIPES = {
    "softmax l2=1e-3": lambda seed: SGDClassifier(loss="log_loss", alpha=1e-3, max_iter=30,
                                                  tol=1e-3, random_state=seed),
    "softmax l2=1.0": lambda seed: SGDClassifier(loss="log_loss", alpha=1.0, max_iter=30,
                                                 tol=1e-3, random_state=seed),
    "nearest centroid": lambda seed: NearestCentroid(),
    "1-NN": lambda seed: KNeighborsClassifier(n_neighbors=1),
    "MLP one hidden layer": lambda seed: MLPClassifier(hidden_layer_sizes=(64,), max_iter=60,
                                                       random_state=seed),
}


def fit_score(name, X_train, y_train, X_eval, y_eval, seed):
    model = RECIPES[name](seed)
    model.fit(X_train, y_train)
    pred = model.predict(X_eval)
    return model, C.accuracy(y_eval, pred), C.balanced_accuracy(y_eval, pred)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--images", default=None)
    ap.add_argument("--size", type=int, default=16, help="pixel side for the features (default 16)")
    ap.add_argument("--every", type=int, default=8, help="keep every Nth slice (default 8)")
    ap.add_argument("--draws", type=int, default=3)
    ap.add_argument("--dev", type=int, default=243)
    ap.add_argument("--test", type=int, default=104)
    ap.add_argument("--seed", type=int, default=20261212)
    ap.add_argument("--max-minutes", type=float, default=25.0)
    ap.add_argument("--out", default="five_recipes.json")
    args = ap.parse_args()

    started = time.time()
    frame = C.index_images(C.resolve_images_dir(args.images), every=args.every)
    X = C.pixel_features(frame, size=args.size)
    y = frame["label"].to_numpy()
    subjects = frame["subject"].to_numpy()
    scaler = StandardScaler().fit(X)
    X = scaler.transform(X)
    print(f"features {X.shape}, slice-level accuracy is not reported: the unit here is the subject")

    rng = np.random.default_rng(args.seed)
    ids = np.array(sorted(set(subjects)))
    results = []
    for draw in range(args.draws):
        if (time.time() - started) / 60 > args.max_minutes:
            print(f"stopping after {draw} draws: {args.max_minutes:.0f} minute budget reached")
            break
        order = rng.permutation(len(ids))
        dev_ids = set(ids[order[: args.dev]])
        test_ids = set(ids[order[args.dev: args.dev + args.test]])
        dev_mask = np.isin(subjects, list(dev_ids))
        test_mask = np.isin(subjects, list(test_ids))
        if test_mask.sum() == 0:
            print(f"draw {draw + 1}: only {len(ids)} subjects, so there is no untouched set to score; "
                  f"the split needs {args.dev + args.test} and this tree has {len(ids)}")
            continue
        print(f"\ndraw {draw + 1}: development {len(dev_ids)} subjects / {int(dev_mask.sum())} slices, "
              f"untouched {len(test_ids)} / {int(test_mask.sum())}")

        # the two validation schemes, both inside development only
        dev_idx = np.nonzero(dev_mask)[0]
        schemes = {}
        # image-random: slices dealt at random, so people straddle the split
        perm = rng.permutation(len(dev_idx))
        cut = int(0.8 * len(dev_idx))
        schemes["image-random"] = (dev_idx[perm[:cut]], dev_idx[perm[cut:]])
        # grouped: people first
        dev_ids_arr = np.array(sorted(dev_ids))
        dev_perm = rng.permutation(len(dev_ids_arr))
        val_ids = set(dev_ids_arr[dev_perm[: max(1, len(dev_ids_arr) // 5)]])
        val_mask = np.isin(subjects, list(val_ids)) & dev_mask
        schemes["grouped"] = (dev_idx[~np.isin(dev_idx, np.nonzero(val_mask)[0])], np.nonzero(val_mask)[0])

        for scheme, (train_idx, val_idx) in schemes.items():
            scores = {}
            for name in RECIPES:
                _, acc, bal = fit_score(name, X[train_idx], y[train_idx], X[val_idx], y[val_idx], args.seed)
                scores[name] = (acc, bal)
                print(f"  {scheme:12s} {name:22s} val accuracy {acc:.4f}  balanced {bal:.4f}")
            for metric, position in (("accuracy", 0), ("balanced_accuracy", 1)):
                ranked = sorted(scores.items(), key=lambda kv: kv[1][position], reverse=True)
                winner, best = ranked[0]
                margin = best[position] - ranked[1][1][position]
                model, _, _ = fit_score(winner, X[train_idx], y[train_idx], X[val_idx], y[val_idx], args.seed)
                # retrain the winner on all development data, score once on the untouched subjects
                final = RECIPES[winner](args.seed)
                final.fit(X[dev_idx], y[dev_idx])
                test_idx = np.nonzero(test_mask)[0]
                pred = final.predict(X[test_idx])
                test_acc = accuracy_score(y[test_idx], pred)
                test_bal = C.balanced_accuracy(y[test_idx], pred)
                results.append({"draw": draw + 1, "scheme": scheme, "metric": metric,
                                "winner": winner, "val": best[position], "margin": margin,
                                "test_accuracy": test_acc, "test_balanced": test_bal})
                print(f"  {scheme:12s} {metric:18s} winner {winner:22s} val {best[position]:.4f} "
                      f"margin {margin:.4f}  test {test_acc:.4f} acc / {test_bal:.4f} balanced")

    table = pd.DataFrame(results)
    print()
    print("document against reconstruction")
    if table.empty:
        print("  no draw completed inside the time budget; nothing to compare")
        return 1
    for metric in ("accuracy", "balanced_accuracy"):
        for scheme in ("image-random", "grouped"):
            part = table[(table.metric == metric) & (table.scheme == scheme)]
            if part.empty:
                continue
            print(f"  {metric:18s} {scheme:12s} picks {part.winner.mode().iat[0]:22s} "
                  f"mean test accuracy {part.test_accuracy.mean():.4f}")
    doc = DOC["accuracy"]
    print(f"  document, accuracy:        image-random {doc['image_random_pick']}, grouped {doc['grouped_pick']}, "
          f"test {doc['test'][0]:.4f} against {doc['test'][1]:.4f}")
    doc = DOC["balanced_accuracy"]
    print(f"  document, balanced acc.:   grouped {doc['grouped_pick']}, "
          f"test {doc['test'][0]:.4f} against {doc['test'][1]:.4f}, "
          f"difference {doc['difference'][0]:+.4f} [{doc['difference'][1]:+.3f}, {doc['difference'][2]:+.3f}]")
    print()
    print("Read the winner names as the result, not the levels: the document's claim is that the")
    print("scheme changes which model you would pick. A different feature instrument can move the")
    print("levels without touching that claim, and this script does not tune to close the gap.")
    C.write_json(args.out, {"document": DOC, "draws": results})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
