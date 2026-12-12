#!/usr/bin/env python3
"""Check that every experiment directory carries a run spec, and that no field is empty.

A run spec is `experiments/<dir>/run_spec.json`. It holds the fields the paper's
construction record names, so that a reader can rebuild an arm and land on the same
cells without asking anyone. The rule this check enforces is simple: every experiment
directory has a spec, and every field in it either carries a value or says
`unrecorded` with a note naming what the reconstruction found. An empty field is the
failure this exists to prevent, because an empty field looks like an answer.

    python3 scripts/check_run_specs.py            # verify; exit 1 on any problem
    python3 scripts/check_run_specs.py --root DIR # check another tree, for the self-test
"""
import argparse
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPEC_NAME = "run_spec.json"

# The construction record, field by field. These are required in every spec.
REQUIRED = [
    "input",
    "input_hash",
    "sampling_rule",
    "split_construction",
    "split_seed",
    "fold_population",
    "model",
    "init_seed",
    "training_budget",
    "aggregation_rule",
    "evaluation_level",
    "metric_definitions",
    "bootstrap_seed",
    "artefact",
]
# Context: which part of the paper the directory serves, and which rows it backs.
CONTEXT = ["paper", "claim_rows"]


def experiment_dirs(root):
    base = os.path.join(root, "experiments")
    if not os.path.isdir(base):
        return []
    out = []
    for name in sorted(os.listdir(base)):
        path = os.path.join(base, name)
        if not os.path.isdir(path):
            continue
        if name.startswith(".") or name == "__pycache__":
            continue
        out.append((name, path))
    return out


def check_value(value):
    """Return None when the value is acceptable, else the reason it is not."""
    if isinstance(value, str):
        if value.strip():
            return None
        return "empty string"
    if isinstance(value, dict):
        if value.get("unrecorded") is not True:
            return "object is not marked unrecorded"
        note = value.get("note")
        if not isinstance(note, str) or not note.strip():
            return "unrecorded without a note"
        return None
    if value is None:
        return "null"
    return "wrong type (%s)" % type(value).__name__


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=ROOT)
    args = ap.parse_args()
    root = os.path.abspath(args.root)

    problems = []
    rows = []
    dirs = experiment_dirs(root)
    if not dirs:
        print("no experiments/ directory under %s" % root)
        return 1

    for name, path in dirs:
        spec_path = os.path.join(path, SPEC_NAME)
        if not os.path.exists(spec_path):
            problems.append("%s: no %s" % (name, SPEC_NAME))
            continue
        try:
            with open(spec_path, encoding="utf-8") as fh:
                spec = json.load(fh)
        except Exception as exc:  # noqa: BLE001 - report, do not crash
            problems.append("%s: %s does not parse (%s)" % (name, SPEC_NAME, exc))
            continue
        if not isinstance(spec, dict):
            problems.append("%s: %s is not an object" % (name, SPEC_NAME))
            continue

        if spec.get("experiment") != name:
            problems.append("%s: experiment field reads %r" % (name, spec.get("experiment")))

        unrecorded = []
        for key in CONTEXT + REQUIRED:
            if key not in spec:
                problems.append("%s: missing field %s" % (name, key))
                continue
            reason = check_value(spec[key])
            if reason:
                problems.append("%s: field %s %s" % (name, key, reason))
            elif isinstance(spec[key], dict):
                unrecorded.append(key)
        extra = sorted(set(spec) - set(CONTEXT) - set(REQUIRED) - {"experiment"})
        if extra:
            problems.append("%s: unknown field(s) %s" % (name, ", ".join(extra)))
        rows.append((name, len(CONTEXT) + len(REQUIRED), unrecorded))

    width = max([len(r[0]) for r in rows] + [10])
    print("%-*s  fields  unrecorded" % (width, "experiment"))
    for name, count, unrecorded in rows:
        detail = ", ".join(unrecorded) if unrecorded else "-"
        print("%-*s  %6d  %s" % (width, name, count, detail))

    total_unrecorded = sum(len(r[2]) for r in rows)
    print(
        "\n%d experiment directories, %d with a spec, %d unrecorded fields across them"
        % (len(dirs), len(rows), total_unrecorded)
    )
    if problems:
        print("\n%d problem(s):" % len(problems))
        for p in problems:
            print("  " + p)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
