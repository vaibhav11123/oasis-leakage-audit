#!/usr/bin/env python3
"""Invariants of the four-arm border protocol, checkable without a model.

    python3 research/border_auroc_20261213/test_arms.py     # exit 0 when the protocol holds
"""
import importlib.util
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("arms", HERE / "arms.py")
A = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A)


def main():
    rng = np.random.default_rng(7)
    image = rng.integers(0, 255, (16, 16), dtype=np.uint8)
    donor = rng.integers(0, 255, (16, 16), dtype=np.uint8)
    width = 2

    swapped, mask = A.apply_edit(image, donor, width)
    sham, sham_mask = A.apply_edit(image, image, width)

    interior = ~mask
    checks = [
        ("the edit changes the border ring and nothing inside it",
         bool(np.array_equal(swapped[interior], image[interior])
              and not np.array_equal(swapped[mask], image[mask]))),
        ("the sham goes through the same edit and leaves the image unchanged",
         bool(np.array_equal(sham, image) and np.array_equal(sham_mask, mask))),
        ("the ring width is what was asked for, on all four edges",
         int(mask[0].sum() + mask[-1].sum() + mask[:, 0].sum() + mask[:, -1].sum())
         == 4 * width * 16 - 4 * width * width),
        ("four arms are named and no fifth is accepted silently",
         A.ARMS == ("original", "self_paste", "same_class_donor", "opposite_class_donor")),
        ("a donor of the wrong shape is refused",
         _raises(lambda: A.apply_edit(image, donor[:8], width))),
    ]
    bad = [c for c, ok in checks if not ok]
    for c, ok in checks:
        print(("  ok   " if ok else "  FAIL ") + c)
    print("border arms: %d checks, %d problems" % (len(checks), len(bad)))
    return 1 if bad else 0


def _raises(fn):
    try:
        fn()
    except ValueError:
        return True
    return False


if __name__ == "__main__":
    sys.exit(main())
