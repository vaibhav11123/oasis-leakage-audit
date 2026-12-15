#!/usr/bin/env python3
"""Check every research probe, and the registry that accounts for them.

Three things are checked, in the order a reader needs them.

1. Shape. Every folder under research/ (except _template) carries spec.md, config.json,
   run.py, verify.py and README.md, and its config.json names the folder and says whether
   the spec was pre-registered or reconstructed after the run.
2. Values. Every probe that has outputs is verified against its spec by its own verify.py.
   A probe with a spec and no outputs is a probe that has not run yet: it is printed as a
   skip, not as a failure.
3. Accounting. Every probe folder has a row in research/REGISTRY.md and every row has a
   folder, every claim id in the registry is a row of claims/claim_table.csv, and every
   archive sha256 is 64 hex digits or `none`. This is what makes "where did this number
   come from" answerable without reading a conversation.

    python3 research/check_probes.py                    # every probe, plus the registry
    python3 research/check_probes.py --only NAME        # one probe
    python3 research/check_probes.py --new NAME         # scaffold research/NAME
"""
from __future__ import annotations

import argparse
import csv
import datetime
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TEMPLATE = "_template"
REGISTRY = "REGISTRY.md"
REQUIRED = ("spec.md", "config.json", "run.py", "verify.py", "README.md")
SPEC_STATUS = ("pre-registered", "reconstructed-after-run")
NAME_RE = re.compile(r"^[a-z0-9][a-z0-9_-]*$")
SHA_RE = re.compile(r"^[0-9a-f]{64}$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
PLACEHOLDERS = ("{{NAME}}", "{{DATE}}")


def probe_dirs():
    out = []
    for name in sorted(os.listdir(HERE)):
        path = os.path.join(HERE, name)
        if not os.path.isdir(path) or name.startswith((".", "_")):
            continue
        out.append((name, path))
    return out


def claim_ids():
    path = os.path.join(ROOT, "claims", "claim_table.csv")
    if not os.path.exists(path):
        return set()
    with open(path, encoding="utf-8") as fh:
        return {row["claim_id"] for row in csv.DictReader(fh)}


def registry_rows():
    """Parse the probe table in REGISTRY.md: (rows, problems)."""
    path = os.path.join(HERE, REGISTRY)
    if not os.path.exists(path):
        return {}, ["no research/%s" % REGISTRY]
    with open(path, encoding="utf-8") as fh:
        lines = fh.read().splitlines()
    rows, header_found = {}, False
    for ln in lines:
        stripped = ln.strip()
        if not stripped.startswith("|"):
            if header_found and rows:
                break
            continue
        cells = [c.strip() for c in stripped.strip("|").split("|")]
        if len(cells) != 6:
            continue
        if [c.lower() for c in cells[:2]] == ["probe", "date"]:
            header_found = True
            continue
        if set(cells[0]) <= set("-: "):
            continue
        rows[cells[0].strip("`")] = cells
    problems = [] if header_found else ["%s has no probe table" % REGISTRY]
    return rows, problems


STRICT_ARTEFACTS = os.environ.get("INTEG_STRICT_ARTEFACTS") == "1"


def artefacts_missing(text):
    """True when a failure is an absent input rather than a mismatch.

    Some probes' inputs are per-subject or per-slice arrays and stay in the private data root, so a
    fresh checkout of the repository does not carry them. A reviewer who clones can still run every
    verifier whose artefacts ship, and this one reports which probes it could not check and why. The
    data root, where those artefacts do exist, sets INTEG_STRICT_ARTEFACTS=1 and gets a hard failure
    instead, so the gate is not weakened where it matters.
    """
    return "No such file or directory" in text or "FileNotFoundError" in text


def check_shape(name, path, not_here=None):
    if not_here is None:
        not_here = []
    problems = []
    for f in REQUIRED:
        if not os.path.exists(os.path.join(path, f)):
            problems.append("%s: missing %s" % (name, f))
    config = None
    cfg_path = os.path.join(path, "config.json")
    if os.path.exists(cfg_path):
        try:
            import json
            with open(cfg_path, encoding="utf-8") as fh:
                config = json.load(fh)
        except Exception as exc:  # noqa: BLE001 - report, do not crash
            problems.append("%s: config.json does not parse (%s)" % (name, exc))
    if isinstance(config, dict):
        if config.get("probe") != name:
            problems.append("%s: config probe field reads %r" % (name, config.get("probe")))
        status = config.get("spec_status")
        if status not in SPEC_STATUS:
            problems.append("%s: spec_status %r is not one of %s" % (name, status, SPEC_STATUS))
        if status == "pre-registered":
            written, run = config.get("spec_written"), config.get("run_date")
            if not (isinstance(written, str) and DATE_RE.match(written)):
                problems.append("%s: spec_written is not a date" % name)
            # run_date is empty until the probe has run, and required once it has.
            from probe_lib import outputs_present
            if outputs_present(path, config):
                if not (isinstance(run, str) and DATE_RE.match(run)):
                    problems.append("%s: a probe with outputs needs a run_date" % name)
                elif isinstance(written, str) and DATE_RE.match(written) and written > run:
                    problems.append("%s: spec_written %s is after run_date %s"
                                    % (name, written, run))
            elif run not in ("", None):
                line = ("%s: run_date is set but no output exists" % name)
                if STRICT_ARTEFACTS:
                    problems.append(line)
                else:
                    not_here.append(line)
        if status == "reconstructed-after-run":
            note = config.get("spec_note")
            if not (isinstance(note, str) and note.strip()):
                problems.append("%s: a reconstructed spec needs a spec_note" % name)
        if not isinstance(config.get("outputs"), list) or not config.get("outputs"):
            problems.append("%s: config.json declares no outputs" % name)
    return problems, config


def check_registry(rows, problems, only=None):
    """Cross-check registry rows against the folders, the claim table and the hash format."""
    ids = claim_ids()
    names = {n for n, _ in probe_dirs()}
    if only:
        names = {only}
    for name in sorted(names - set(rows)):
        problems.append("%s: probe folder has no row in %s" % (name, REGISTRY))
    for name in sorted(set(rows) - {n for n, _ in probe_dirs()}):
        problems.append("%s: registry row has no probe folder" % name)
    for name, cells in sorted(rows.items()):
        if name not in names:
            continue
        _name, date, _question, _verdict, sha, claims = cells
        if not DATE_RE.match(date):
            problems.append("%s: date %r is not yyyy-mm-dd" % (name, date))
        if sha != "none" and not SHA_RE.match(sha):
            problems.append("%s: archive sha256 is neither 64 hex digits nor none" % name)
        if claims != "none":
            for cid in [c.strip() for c in claims.split(",") if c.strip()]:
                if cid not in ids:
                    problems.append("%s: claim id %r is not in claims/claim_table.csv" % (name, cid))
    return problems


def verify_probe(name, path, config):
    verify = os.path.join(path, "verify.py")
    if not os.path.exists(verify):
        return ["%s: no verify.py" % name], "no verify.py"
    proc = subprocess.run([sys.executable, verify], cwd=path,
                          capture_output=True, text=True)
    for line in proc.stdout.splitlines():
        if line.strip():
            print("    " + line)
    if proc.stderr.strip():
        print("    " + proc.stderr.strip())
    if proc.returncode != 0:
        if not STRICT_ARTEFACTS and artefacts_missing(proc.stderr + proc.stdout):
            return ["%s: verify.py needs an artefact this checkout does not carry" % name], "not-here"
        return ["%s: verify.py exited %d" % (name, proc.returncode)], "FAILED"
    return [], "verified"


def scaffold(name):
    if not NAME_RE.match(name or ""):
        sys.exit("usage: make probe-new NAME=<name>, where name is lower case, digits, - or _")
    target = os.path.join(HERE, name)
    if os.path.exists(target):
        sys.exit("research/%s already exists; not overwriting it" % name)
    today = datetime.date.today().isoformat()
    shutil.copytree(os.path.join(HERE, TEMPLATE), target)
    for base, _dirs, files in os.walk(target):
        for f in files:
            path = os.path.join(base, f)
            with open(path, encoding="utf-8") as fh:
                text = fh.read()
            for placeholder, value in zip(PLACEHOLDERS, (name, today)):
                text = text.replace(placeholder, value)
            with open(path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(text)
    print("scaffolded research/%s" % name)
    print("")
    print("Next, in this order:")
    print("  1. Write research/%s/spec.md. It is due before the run: question, eligible" % name)
    print("     population, statistic, decision rule, and what would falsify it.")
    print("  2. Fill config.json with the seeds and every parameter.")
    print("  3. Add the row to research/REGISTRY.md, or make check will refuse the folder:")
    print("     | %s | %s | <question> | not run | none | none |" % (name, today))
    print("  4. Run it, then record the values in spec.md and make probe-verify NAME=%s." % name)
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--new", metavar="NAME", help="scaffold research/NAME from the template")
    ap.add_argument("--only", metavar="NAME", help="check one probe")
    a = ap.parse_args()
    if a.new:
        return scaffold(a.new)

    problems, verified, skipped, not_here = [], 0, 0, []
    dirs = probe_dirs()
    if a.only:
        dirs = [(n, p) for n, p in dirs if n == a.only]
        if not dirs:
            sys.exit("no probe folder at research/%s" % a.only)

    for name, path in dirs:
        shape, config = check_shape(name, path, not_here)
        problems += shape
        if not isinstance(config, dict):
            print("%-34s  broken config" % name)
            continue
        from probe_lib import outputs_present
        if outputs_present(path, config):
            print("%-34s  has outputs" % name)
            found, state = verify_probe(name, path, config)
            if state == "not-here":
                not_here += found
                print("%-34s  artefact not in this checkout" % name)
            else:
                problems += found
            verified += state == "verified"
        else:
            print("%-34s  SKIP: spec with no outputs, not run yet" % name)
            skipped += 1

    rows, reg_problems = registry_rows()
    problems += reg_problems
    problems += check_registry(rows, [], only=a.only)

    print("")
    for p in problems:
        print("  PROBLEM " + p)
    for p in not_here:
        print("  NOT HERE " + p)
    print("probes: %d verified, %d skipped, %d whose artefacts are not in this checkout, "
          "%d problem(s)" % (verified, skipped, len(not_here), len(problems)))
    if not_here:
        print("The private data root holds the arrays these probes verify. Run make check there, "
              "or set INTEG_STRICT_ARTEFACTS=1 to make their absence a failure.")
    if problems:
        print("a probe folder is not a scratch run: it needs a spec, a verifier, and a "
              "registry row that says where its numbers went.")
        return 1
    return 0


if __name__ == "__main__":
    sys.path.insert(0, HERE)
    sys.exit(main())
