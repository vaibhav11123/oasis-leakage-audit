#!/usr/bin/env python3
"""Hermetic checks for scripts/verify_claim.py claim→probe resolution.

No probe subprocess: asserts on resolve_claim / probe_for / artefact_display only.
Wired into `make test`.

    python3 scripts/test_verify_claim.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import verify_claim as vc  # noqa: E402


def fail(msg: str) -> None:
    print("FAIL: %s" % msg)
    raise SystemExit(1)


def main() -> int:
    rows = vc.load_rows()
    if len(rows) < 47:
        fail("claim table too short for row-47 case (%d rows)" % len(rows))

    # id → linear_converged probe; artefact is cells.json
    l01 = vc.resolve_claim("L01", rows)
    if (l01.get("claim_id") or "").strip() != "L01":
        fail("L01 resolved to %r" % l01.get("claim_id"))
    probe_l01 = vc.probe_for(l01)
    if probe_l01 != "linear_converged_20261215":
        fail("L01 probe expected linear_converged_20261215, got %r" % probe_l01)
    art_l01 = vc.artefact_display(l01.get("provenance") or "")
    if "cells.json" not in art_l01:
        fail("L01 artefact should name cells.json, got %r" % art_l01)

    # 1-based row 47 → N09 → cnn_refit
    n09 = vc.resolve_claim("47", rows)
    if (n09.get("claim_id") or "").strip() != "N09":
        fail("row 47 expected N09, got %r" % n09.get("claim_id"))
    probe_n09 = vc.probe_for(n09)
    if probe_n09 != "cnn_refit_20261215":
        fail("N09 probe expected cnn_refit_20261215, got %r" % probe_n09)

    # archive row → no probe
    o01 = vc.resolve_claim("O01", rows)
    if (o01.get("claim_id") or "").strip() != "O01":
        fail("O01 resolved to %r" % o01.get("claim_id"))
    if vc.probe_for(o01) is not None:
        fail("O01 should have no probe, got %r" % vc.probe_for(o01))
    report = vc.format_report(o01, "deadbeef", None)
    if "no live probe" not in report:
        fail("archive report should state no live probe:\n%s" % report)

    # unknown → UnknownClaim
    try:
        vc.resolve_claim("NOT_A_CLAIM", rows)
    except vc.UnknownClaim:
        pass
    else:
        fail("NOT_A_CLAIM should raise UnknownClaim")

    print("test_verify_claim: L01, row 47→N09, O01 no-probe, unknown — ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
