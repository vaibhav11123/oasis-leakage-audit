#!/usr/bin/env python3
"""Check the probe's evidence without refitting: bundle hashes, and the receipt that carries the replay.

    python3 research/border_refit_20261215/verify.py

Fails if a bundle file is missing or its hash moved, if the receipt shows any per-patient difference,
or if the receipt was produced inside this checkout, which would not be recovery.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STORE = os.path.expanduser("~/oasis-audit-data/border_refit_20261215")
RECEIPT = os.path.join(HERE, "outputs", "replay_receipt.json")
import importlib.util
spec = importlib.util.spec_from_file_location("p", os.path.join(HERE, "protocol.py"))
P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)

problems = []
manifest_path = os.path.join(STORE, "manifest.json")
if not os.path.exists(manifest_path):
    # Phrase must match research/check_probes.artefacts_missing so a public
    # checkout without ~/oasis-audit-data is NOT HERE, not a hard PROBLEM.
    problems.append("No such file or directory: %s" % manifest_path)
else:
    m = json.load(open(manifest_path, encoding="utf-8"))
    for rel, want in m["files"].items():
        full = os.path.join(STORE, rel)
        if not os.path.exists(full):
            problems.append("missing bundle file %s" % rel)
        elif P.sha256_file(full) != want:
            problems.append("hash moved for %s" % rel)
    recorded = os.path.join(HERE, "outputs", "bundle_manifest.sha256")
    if os.path.exists(recorded):
        want = open(recorded).read().strip()
        if P.sha256_file(manifest_path) != want:
            problems.append("manifest hash does not match outputs/bundle_manifest.sha256")
if not os.path.exists(RECEIPT):
    problems.append("no replay receipt at %s" % RECEIPT)
else:
    r = json.load(open(RECEIPT, encoding="utf-8"))
    if int(r.get("per_patient_differences", -1)) != 0:
        problems.append("receipt reports %s per-patient differences" % r.get("per_patient_differences"))
    if int(r.get("hashes_verified", 0)) < 1:
        problems.append("receipt verified no hashes")
    if os.path.abspath(r.get("bundle_dir", "")).startswith(os.path.abspath(os.path.dirname(os.path.dirname(HERE))) + os.sep):
        problems.append("receipt replayed inside the checkout")
for p in problems:
    print("PROBLEM " + p)
print("border_refit_20261215: %d problem(s)" % len(problems))
sys.exit(1 if problems else 0)
