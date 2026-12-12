#!/usr/bin/env python3
"""Write one provenance record per result.

A result without a record of the command, the seed, the input bytes and the
script version is not reproducible, so every script that writes a result calls
this one. Hashes are of the files actually read on this run; nothing is typed in
by hand.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


def sha256(path: Path) -> str | None:
    if not path.exists():
        return None
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def script_version() -> str:
    h = hashlib.sha256()
    for p in sorted(Path("scripts").glob("*.py")):
        h.update(p.name.encode())
        h.update(p.read_bytes())
    return h.hexdigest()[:16]


def git_commit() -> str | None:
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True,
                              text=True, check=True).stdout.strip()
    except Exception:
        return None


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--result-id", required=True)
    ap.add_argument("--command", required=True)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--inputs", nargs="*", default=[])
    ap.add_argument("--outputs", nargs="*", default=[])
    ap.add_argument("--out", default="provenance")
    args = ap.parse_args()

    rec = {
        "result_id": args.result_id,
        "command": args.command,
        "seed": args.seed,
        "script_version": script_version(),
        "git_commit": git_commit(),
        "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "python": platform.python_version(),
        "platform": platform.platform(),
        "inputs": {p: sha256(Path(p)) for p in args.inputs},
        "outputs": {p: sha256(Path(p)) for p in args.outputs},
        "note": "sha256 null means the file was not present on this run",
    }
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"{args.result_id}.json"
    path.write_text(json.dumps(rec, indent=2) + "\n")
    print(f"provenance -> {path}")


if __name__ == "__main__":
    main()
