#!/usr/bin/env python3
"""The export must be found and must be the verified export, before anything is decoded.

Two checks, both cheap: a path given on the command line or in the environment is the one used, and
a file that is not the verified export is refused by hash rather than by its file or subject counts.

    python3 research/exposure_curve_20261215/test_inputs.py     # exit 0 when both hold
"""
import importlib.util
import os
import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("exposure_run", HERE / "run.py")
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)


def main():
    checks = []

    with tempfile.TemporaryDirectory() as tmp:
        fake = pathlib.Path(tmp) / "imagesoasis.zip"
        fake.write_bytes(b"not the export")
        caught = False
        try:
            R.resolve_zip(str(fake))
        except SystemExit as exc:
            caught = "not the verified export" in str(exc)
        checks.append(("a file that is not the verified export is refused by hash", caught))

        caught_missing = False
        try:
            R.resolve_zip(str(pathlib.Path(tmp) / "absent.zip"))
        except SystemExit as exc:
            caught_missing = "is not at" in str(exc)
        checks.append(("an absent export says where it looked", caught_missing))

        real = os.environ.get("OASIS_AUDIT_EXPORT") or R.CFG["inputs"]["hashes"]["zip_path"]
        if os.path.exists(real):
            resolved = R.resolve_zip(real)
            checks.append(("the verified export resolves and passes its hash check",
                           os.path.samefile(resolved, real)))
        else:
            print("  skipped: the verified export is not on this machine")

    bad = [c for c, ok in checks if not ok]
    for c, ok in checks:
        print(("  ok   " if ok else "  FAIL ") + c)
    print("exposure inputs: %d checks, %d problems" % (len(checks), len(bad)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
