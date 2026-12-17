#!/usr/bin/env python3
"""Resolve a claim id (or 1-based table row) to its probe and run that probe's verifier.

The claim table is the spine a reader already has; `make probe-verify NAME=…` needs the
probe folder name. This script bridges the two: look up the row, print claim / estimate /
artefact / commit / probe, then hand off to `research/check_probes.py --only` when a probe
exists.

    python3 scripts/verify_claim.py L01
    python3 scripts/verify_claim.py 47
    make verify CLAIM=L01

Exit: 2 unknown claim; 0 with a clear message when the row has no probe; otherwise the
probe checker's exit code.
"""
from __future__ import annotations

import csv
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TABLE = ROOT / "claims" / "claim_table.csv"
RESEARCH = ROOT / "research"


class UnknownClaim(LookupError):
    """Token is neither a claim_id nor a valid 1-based data-row index."""


def load_rows(table: Path = TABLE) -> list[dict[str, str]]:
    with table.open(encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def resolve_claim(token: str, rows: list[dict[str, str]] | None = None) -> dict[str, str]:
    """Resolve claim_id (case-insensitive) or 1-based CSV data-row index."""
    if rows is None:
        rows = load_rows()
    raw = (token or "").strip()
    if not raw:
        raise UnknownClaim("empty claim token")

    by_id = { (r.get("claim_id") or "").strip().upper(): r for r in rows }
    key = raw.upper()
    if key in by_id:
        return by_id[key]

    if raw.isdigit():
        idx = int(raw)
        if 1 <= idx <= len(rows):
            return rows[idx - 1]
        raise UnknownClaim(
            "row %d is out of range (table has %d data rows)" % (idx, len(rows))
        )

    raise UnknownClaim("unknown claim %r" % raw)


def probe_for(row: dict[str, str]) -> str | None:
    """Probe folder for a claim row, or None when there is no live probe to verify.

    Resolution: (a) provenance path:research/<probe>/… → that probe; (b) else source_run
    first token if research/<token>/ exists as a probe folder; else none.
    """
    prov = (row.get("provenance") or "").strip()
    if prov.startswith("path:research/"):
        rest = prov[len("path:research/") :]
        name = rest.split("/", 1)[0].strip()
        if name and (RESEARCH / name).is_dir():
            return name

    source = (row.get("source_run") or "").strip()
    if source:
        token = source.split()[0].strip()
        if token and (RESEARCH / token).is_dir():
            return token
    return None


def artefact_display(provenance: str) -> str:
    """Human-facing artefact location from the provenance cell."""
    text = (provenance or "").strip()
    if not text:
        return "(none)"
    if text.startswith("path:"):
        return text[len("path:") :]
    if text.startswith("archive:"):
        return text
    return text


def current_commit() -> str:
    try:
        out = subprocess.run(
            ["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"],
            capture_output=True,
            text=True,
            check=False,
        )
        if out.returncode == 0:
            return out.stdout.strip() or "(unknown)"
    except OSError:
        pass
    return "(unknown)"


def format_report(row: dict[str, str], commit: str, probe: str | None) -> str:
    claim_id = (row.get("claim_id") or "").strip()
    estimate = (row.get("estimate") or "").strip()
    artefact = artefact_display(row.get("provenance") or "")
    lines = [
        "claim:     %s" % claim_id,
        "estimate:  %s" % estimate,
        "artefact:  %s" % artefact,
        "commit:    %s" % commit,
        "probe:     %s" % (probe if probe else "(none)"),
    ]
    if probe is None:
        lines.append(
            "no live probe for this claim; nothing further to verify"
        )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1 or args[0] in ("-h", "--help"):
        print("usage: verify_claim.py <claim_id|row>", file=sys.stderr)
        return 2

    try:
        rows = load_rows()
        row = resolve_claim(args[0], rows)
    except UnknownClaim as exc:
        print("FAIL: %s" % exc, file=sys.stderr)
        return 2
    except FileNotFoundError as exc:
        print("FAIL: %s" % exc, file=sys.stderr)
        return 2

    probe = probe_for(row)
    print(format_report(row, current_commit(), probe), flush=True)
    if probe is None:
        return 0

    cmd = [sys.executable, str(ROOT / "research" / "check_probes.py"), "--only", probe]
    result = subprocess.run(cmd, cwd=str(ROOT))
    return int(result.returncode)


if __name__ == "__main__":
    sys.exit(main())
