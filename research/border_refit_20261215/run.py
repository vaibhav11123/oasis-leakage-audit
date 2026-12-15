#!/usr/bin/env python3
"""The probe's entry point. The protocol, the fit and the arms live in protocol.py.

    python3 research/border_refit_20261215/run.py fit     # fit, score, write the bundle
    python3 research/border_refit_20261215/run.py arms    # regenerate the arms from a bundle
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("border_refit_protocol", os.path.join(HERE, "protocol.py"))
P = importlib.util.module_from_spec(spec)
spec.loader.exec_module(P)

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "fit"
    if cmd == "fit":
        sys.exit(P.cmd_fit("/home/sandbox/oasis/imagesoasis.zip", P.STORE, os.path.join(HERE, "outputs")))
    if cmd == "arms":
        sys.exit(P.cmd_arms(sys.argv[2] if len(sys.argv) > 2 else P.STORE,
                            sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, "outputs")))
    raise SystemExit("unknown command %s" % cmd)
