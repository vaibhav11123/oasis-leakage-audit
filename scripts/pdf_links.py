#!/usr/bin/env python3
"""Point the caption jumps at the appendix, and test them from the exported PDF.

wkhtmltopdf writes a `#fragment` href as a file:// URI with the fragment on the end, which
resolves for nobody, so an internal jump has to be made after the render. This finds those
annotations, resolves each fragment to the appendix section carrying the same label, and
rewrites the annotation as a GoTo. `--check` reports without writing, so the same code tests
the file a reviewer holds.
"""
import argparse
import json
import os
import re
import sys

from pypdf import PdfReader, PdfWriter
from pypdf.generic import ArrayObject, DictionaryObject, NameObject

HERE = os.path.dirname(os.path.abspath(__file__))
SPEC = os.path.join(HERE, "..", "docs", "evidence-anchors.json")


def norm(t):
    return re.sub(r"\s+", " ", t or "").strip()


def run(path, check=False):
    spec = json.load(open(SPEC, encoding="utf-8"))
    labels = {k: norm(v.get("label", k)) for k, v in spec["anchors"].items()}
    reader = PdfReader(path)
    texts = []
    for page in reader.pages:
        try:
            texts.append(norm(page.extract_text()))
        except Exception:
            texts.append("")
    start = next((i for i, t in enumerate(texts) if "Evidence appendix" in t), None)
    if start is None:
        print("%s: no evidence appendix in this document" % path)
        return 1
    target = {}
    for key, label in labels.items():
        for i in range(start, len(texts)):
            if label in texts[i]:
                target[key] = i
                break
    fixed, unresolved, found, already = 0, [], set(), 0
    writer = PdfWriter(clone_from=path)
    for page in writer.pages:
        annots = page.get("/Annots")
        if not annots:
            continue
        for ref in list(annots):
            ann = ref.get_object()
            action = ann.get("/A")
            if not action:
                continue
            if action.get("/S") == "/GoTo":
                already += 1
                continue
            if "/URI" not in action:
                continue
            m = re.search(r"#evidence-([A-Za-z0-9_.-]+)$", str(action["/URI"]))
            if not m:
                continue
            key = m.group(1)
            if key not in target:
                unresolved.append(key)
                continue
            found.add(key)
            ann[NameObject("/A")] = DictionaryObject({
                NameObject("/S"): NameObject("/GoTo"),
                NameObject("/D"): ArrayObject([writer.pages[target[key]].indirect_reference,
                                               NameObject("/Fit")]),
            })
            fixed += 1
    if not check and fixed:
        with open(path, "wb") as fh:
            writer.write(fh)
    missing = sorted(set(labels) - found)
    if fixed or unresolved:
        tail = "; sections with no caption pointing at them: " + (", ".join(missing) or "none")
    else:
        tail = "; all caption jumps are internal"
    print("%s: %d resolved now, %d already internal, %d unresolved%s"
          % (path, fixed, already, len(unresolved), tail))
    return 0 if not unresolved else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf", nargs="+")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    rc = 0
    for p in a.pdf:
        rc |= run(p, a.check)
    sys.exit(rc)
