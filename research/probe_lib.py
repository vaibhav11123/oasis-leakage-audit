"""Shared machinery for research probes: spec parsing, declared-value checks, pinned files.

A probe's spec.md carries one table of declared values under the heading
`## Declared values`:

    | value | declared | file |
    | --- | --- | --- |
    | effect_direction_matched.mean | 0.200 | delivered/results.json |

`value` is a dotted path into the JSON file, with `[n]` for a list index. `declared` is the
number as the probe reports it, compared at the number of decimal places it is written with,
so 0.200 passes on 0.2004 and fails on 0.201. `file` is relative to the probe folder.

Nothing here knows about any particular probe. The probe's own verify.py calls run_verify()
with an optional list of extra checks, so a probe can assert something the table cannot say
without a second copy of this file.
"""
from __future__ import annotations

import hashlib
import json
import os
import re

SPEC = "spec.md"
CONFIG = "config.json"
SPEC_HEADING = "declared values"
NUMBER = re.compile(r"^-?\d*\.\d+$")
INTEGER = re.compile(r"^-?\d+$")
TOKEN = re.compile(r"""\.?([^.\[\]]+)|\[\s*(?:"([^"]*)"|'([^']*)'|(\d+))\s*\]""")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def _is_values_heading(line):
    """`## Declared values` and `## 6. Declared values` are the same heading."""
    text = line.strip()
    if not text.startswith("#"):
        return False
    text = text.lstrip("#").strip()
    text = re.sub(r"^\d+[.)]\s*", "", text)
    return text.lower().rstrip(":") == SPEC_HEADING


def parse_declared(spec_path):
    """Return (values, has_section). A value is (key, declared, file)."""
    with open(spec_path, encoding="utf-8") as fh:
        lines = fh.read().splitlines()
    try:
        start = next(i for i, ln in enumerate(lines)
                     if _is_values_heading(ln))
    except StopIteration:
        return [], False
    values, seen_table = [], False
    for ln in lines[start + 1:]:
        stripped = ln.strip()
        if stripped.startswith("|"):
            seen_table = True
            cells = [c.strip() for c in stripped.strip("|").split("|")]
            if len(cells) != 3:
                continue
            if set(cells[0]) <= set("-: ") or cells[0].lower() == "value":
                continue
            values.append((cells[0].strip("`"), cells[1].strip("`"), cells[2].strip("`")))
            continue
        if seen_table:
            break
        if stripped.startswith("#"):
            break
    return values, True


def resolve(obj, path):
    """Resolve `a.b[0].c`, or `["key.with.dots"].c`, against a parsed JSON object.

    A key that contains a dot cannot be written as a dotted segment, so it goes in
    brackets and quotes: `["logitT0.5"].pull`.
    """
    cur = obj
    for m in TOKEN.finditer(path):
        name = m.group(1)
        if name is not None:
            if not isinstance(cur, dict) or name not in cur:
                raise KeyError(path)
            cur = cur[name]
            continue
        if m.group(4) is not None:
            cur = cur[int(m.group(4))]
            continue
        key = m.group(2) if m.group(2) is not None else m.group(3)
        if not isinstance(cur, dict) or key not in cur:
            raise KeyError(path)
        cur = cur[key]
    return cur


def matches(actual, declared):
    """Compare at the precision the declared value is written with."""
    if INTEGER.match(declared):
        return isinstance(actual, (int, float)) and not isinstance(actual, bool) \
            and int(actual) == int(declared)
    if NUMBER.match(declared):
        decimals = len(declared.split(".")[1])
        try:
            return abs(round(float(actual), decimals) - float(declared)) < 1e-12
        except (TypeError, ValueError):
            return False
    return str(actual) == declared


def load_config(probe_dir):
    with open(os.path.join(probe_dir, CONFIG), encoding="utf-8") as fh:
        return json.load(fh)


def outputs_present(probe_dir, config):
    """True when any declared output exists, i.e. the probe has run at least once."""
    return any(os.path.exists(os.path.join(probe_dir, p)) for p in config.get("outputs", []))


def run_verify(probe_dir, extra=()):
    """Check one probe. Returns 0 when every declared value and pinned file holds."""
    probe_dir = os.path.abspath(probe_dir)
    name = os.path.basename(probe_dir)
    problems, checked = [], 0

    spec_path = os.path.join(probe_dir, SPEC)
    if not os.path.exists(spec_path):
        print("verify %s: no %s" % (name, SPEC))
        return 1
    values, has_section = parse_declared(spec_path)
    if not has_section:
        problems.append("%s has no '%s' section" % (SPEC, SPEC_HEADING))

    try:
        config = load_config(probe_dir)
    except Exception as exc:  # noqa: BLE001 - report, do not crash
        print("verify %s: %s does not parse (%s)" % (name, CONFIG, exc))
        return 1

    outputs = config.get("outputs") or []
    if not outputs:
        problems.append("%s declares no outputs" % CONFIG)
    if not values:
        problems.append("%s declares no values, so a run here could not be checked" % SPEC)

    for rel in outputs:
        if not os.path.exists(os.path.join(probe_dir, rel)):
            problems.append("declared output missing: %s" % rel)

    for key, declared, rel in values:
        if rel not in outputs:
            problems.append("%s: read from %s, which is not in %s outputs" % (key, rel, CONFIG))
            continue
        path = os.path.join(probe_dir, rel)
        if not os.path.exists(path):
            continue
        try:
            with open(path, encoding="utf-8") as fh:
                data = json.load(fh)
            actual = resolve(data, key)
        except Exception as exc:  # noqa: BLE001 - a missing key is a drift, not a crash
            problems.append("%s: not readable from %s (%s)" % (key, rel, type(exc).__name__))
            continue
        checked += 1
        if not matches(actual, declared):
            problems.append("%s: spec says %s, %s has %r" % (key, declared, rel, actual))

    pinned = config.get("delivered_sha256") or {}
    for rel, want in sorted(pinned.items()):
        path = os.path.join(probe_dir, rel)
        if not os.path.exists(path):
            problems.append("pinned file missing: %s" % rel)
        elif sha256(path) != want:
            problems.append("pinned file changed: %s" % rel)
    # A file the repository withholds on purpose: it must be absent, and its hash has to be
    # on record, so the delivery can still be described without publishing the file.
    withheld = config.get("withheld") or {}
    for rel, rec in sorted(withheld.items()):
        if os.path.exists(os.path.join(probe_dir, rel)):
            problems.append("withheld file is in the tree: %s" % rel)
        elif not (isinstance(rec, dict) and len(str(rec.get("sha256", ""))) == 64
                  and str(rec.get("why", "")).strip()):
            problems.append("withheld record for %s needs a sha256 and a why" % rel)

    delivered = os.path.join(probe_dir, "delivered")
    if os.path.isdir(delivered):
        for base, _dirs, files in os.walk(delivered):
            for f in sorted(files):
                rel = os.path.relpath(os.path.join(base, f), probe_dir)
                if rel not in pinned and rel not in withheld:
                    problems.append("delivered file not pinned: %s" % rel)

    edits = config.get("delivered_edits") or {}
    for rel, rec in sorted(edits.items()):
        if not (isinstance(rec, dict) and str(rec.get("why", "")).strip()
                and len(str(rec.get("original_sha256", ""))) == 64):
            problems.append("edit record for %s needs original_sha256 and a why" % rel)

    for description, check in extra:
        try:
            detail = check(probe_dir, config)
            print("  ok   %s%s" % (description, (" (" + detail + ")") if detail else ""))
        except Exception as exc:  # noqa: BLE001 - an extra check reports its own failure
            problems.append("%s: %s" % (description, exc))

    if withheld:
        print("  note %d delivered file(s) withheld from the repository, hashes recorded"
              % len(withheld))
    if edits:
        print("  note %d delivered file(s) edited in place, recorded in config.json"
              % len(edits))
    for p in problems:
        print("  FAIL " + p)
    print("verify %s: %d values checked, %d problems" % (name, checked, len(problems)))
    return 1 if problems else 0
