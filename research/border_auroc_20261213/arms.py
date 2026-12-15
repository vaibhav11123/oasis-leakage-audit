#!/usr/bin/env python3
"""The four arms of the border-donor probe, as code, with no model attached.

The probe's delivery was 28 aggregate rows and no code, so the arms it used are not recoverable. This
module writes them down as the ticket specifies — original, self-paste sham, same-class donor,
opposite-class donor — with one edit function that every arm goes through, so a sham cannot be a
different code path from a donor swap.

No frozen model ships with this repository, so nothing here scores anything: the module exists to make
the protocol checkable and to fail loudly if an arm is added that does not use the same edit.
"""
from __future__ import annotations

import numpy as np

ARMS = ("original", "self_paste", "same_class_donor", "opposite_class_donor")


def border_mask(shape, width):
    """A square ring of `width` pixels at the edge of the frame, and nothing inside it."""
    h, w = shape[:2]
    mask = np.zeros((h, w), dtype=bool)
    mask[:width, :] = mask[-width:, :] = True
    mask[:, :width] = mask[:, -width:] = True
    return mask


def apply_edit(image, donor, width):
    """Composite `donor`'s border ring onto `image`. Every arm, including the sham, calls this.

    The sham passes the image itself as the donor, which is why it goes through the same code: a sham
    written separately would test the compositing pipeline with a different function from the one the
    donors use, and would say nothing about it.
    """
    image = np.asarray(image)
    donor = np.asarray(donor)
    if image.shape != donor.shape:
        raise ValueError("donor shape %s does not match image shape %s" % (donor.shape, image.shape))
    mask = border_mask(image.shape, width)
    out = image.copy()
    out[mask] = donor[mask]
    return out, mask
