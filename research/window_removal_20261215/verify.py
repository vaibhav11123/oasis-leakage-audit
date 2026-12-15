#!/usr/bin/env python3
"""Verify the window-removal probe from its own outputs."""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import probe_lib  # noqa: E402


def arithmetic(probe_dir, config):
    d = json.load(open(os.path.join(probe_dir, "outputs", "windows.json"), encoding="utf-8"))
    w, r = d["windows"], d["results"]
    width = d["params"]["width"]
    if width != 17:
        raise AssertionError("the frozen width is not 17")
    if len(d["params"]["positions"]) != 61:
        raise AssertionError("the axis is not 61 stored positions")
    for fold, sel in w.items():
        for method, win in sel.items():
            if len(win) != width:
                raise AssertionError("%s %s window is %d wide" % (fold, method, len(win)))
            if win != list(range(win[0], win[0] + width)):
                raise AssertionError("%s %s window is not contiguous" % (fold, method))
    if not all(p in d["params"]["positions"] for sel in w.values() for win in sel.values() for p in win):
        raise AssertionError("a selected position is off the axis")
    for name in ("gradient", "occlusion"):
        if r[name]["draws"] != 5:
            raise AssertionError("%s is not the mean over five folds" % name)
        if len(r["paired"][name]["balanced_accuracy"]["ci"]) != 2:
            raise AssertionError("%s has no interval" % name)
    rand = [k for k in r if k.startswith("random_") and k != "random_all"]
    if len(rand) != 200:
        raise AssertionError("the random comparator is not 200 windows")
    if r["random_all"]["draws"] != 1000:
        raise AssertionError("the pooled random comparator is not 1,000 windows")
    for name in ("MIDDLE5", "LOW5", "HIGH5"):
        if len([p for p in r["paired"][name] if p]) == 0:
            raise AssertionError("%s has no paired result" % name)
    return "5 folds, 2 methods, %d random windows, width %d" % (len(rand), width)


def main():
    sys.exit(probe_lib.run_verify(HERE, extra=[("the windows and the budgets", arithmetic)]))


if __name__ == "__main__":
    main()
