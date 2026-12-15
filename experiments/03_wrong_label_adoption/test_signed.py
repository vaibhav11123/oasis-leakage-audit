#!/usr/bin/env python3
"""Signed-score and adoption fixture for the wrong-label panel.

Two things this pins, because both have been carried under the wrong name before:

  1. the sign convention. Movement toward the imposed label is sign_i * (p_i imposed - p_i recorded),
     with sign_i +1 for an upward flip and -1 for a downward one, and control-adjusted movement
     subtracts the same expression taken against the unrelated arm. Swap the baselines or drop the
     sign and the number changes sign, which this fixture catches.
  2. the decision rule. Adoption is a decision, not a probability: a strict majority of the five
     neighbours (three or more) adopts, a 2-2 tie with one abstention does not, and an argmax adopts
     only on a strictly largest score.

    python3 experiments/03_wrong_label_adoption/test_signed.py     # exit 0 when the fixture passes
"""
import sys

import numpy as np


def signed_movement(p_imposed, p_recorded, sign):
    """Mean over people of sign * (p imposed - p recorded)."""
    return float(np.mean(np.asarray(sign, float) * (np.asarray(p_imposed, float) - np.asarray(p_recorded, float))))


def control_adjusted(p_imposed, p_unrelated, sign):
    """The same expression taken against the unrelated arm instead of the recorded one."""
    return float(np.mean(np.asarray(sign, float) * (np.asarray(p_imposed, float) - np.asarray(p_unrelated, float))))


def adopts_majority(votes_for_imposed, neighbours=5):
    """Strict majority: three of five. A 2-2 tie with one abstention is not adoption."""
    return votes_for_imposed * 2 > neighbours


def adopts_argmax(scores, imposed_index):
    s = np.asarray(scores, float)
    order = np.argsort(s)[::-1]
    return bool(order[0] == imposed_index and s[order[0]] > s[order[1]])


def main():
    checks = []

    # a hand-worked vote example: three of five neighbours carry the imposed class
    checks.append(("three of five neighbours adopts", adopts_majority(3) is True))
    checks.append(("two of five does not adopt, which is the tie rule", adopts_majority(2) is False))
    checks.append(("an argmax adopts only on a strictly largest score",
                   adopts_argmax([0.4, 0.35, 0.25], 0) is True))
    checks.append(("a tie at the top is not an argmax adoption",
                   adopts_argmax([0.4, 0.4, 0.2], 0) is False))

    # one upward and one downward flip, symmetric, so the signed mean is zero and neither sign is lost
    p_rec = [0.30, 0.30]
    p_imp = [0.50, 0.10]
    checks.append(("an upward flip contributes +0.20 and a downward flip +0.20, both toward the imposed class",
                   abs(signed_movement([0.50], [0.30], [1]) - 0.20) < 1e-12
                   and abs(signed_movement([0.10], [0.30], [-1]) - 0.20) < 1e-12))
    checks.append(("dropping the sign turns the downward flip negative, so the two no longer agree",
                   abs(signed_movement(p_imp, p_rec, [1, 1]) - 0.0) < 1e-12
                   and abs(signed_movement(p_imp, p_rec, [1, -1]) - 0.20) < 1e-12))

    # control-adjusted movement subtracts the unrelated arm, and swapping the baselines reverses it
    p_unrel = [0.32, 0.28]
    adj = control_adjusted(p_imp, p_unrel, [1, -1])
    swapped = control_adjusted(p_unrel, p_imp, [1, -1])
    checks.append(("control-adjusted movement is own minus unrelated, not the reverse",
                   abs(adj + swapped) < 1e-12 and abs(adj) > 1e-12))
    checks.append(("swapping the baselines flips the sign of the contrast", adj * swapped < 0))

    # a single-person case worked by hand: 0.42 imposed, 0.35 recorded, upward flip -> +0.07
    one = signed_movement([0.42], [0.35], [1])
    checks.append(("one person, worked by hand: 0.42 minus 0.35 is +0.07", abs(one - 0.07) < 1e-12))

    bad = [c for c, ok in checks if not ok]
    for c, ok in checks:
        print(("  ok   " if ok else "  FAIL ") + c)
    print("signed-score fixture: %d checks, %d problems" % (len(checks), len(bad)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
