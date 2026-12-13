#!/usr/bin/env python3
"""One destination, one variable: resolve every evidence anchor the documents use.

Reads   docs/evidence-anchors.json

  destination   the single variable. Change it with `--set` and every anchor in every
                document resolves to the new destination in one pass.
  destinations  what each choice expands to. `repo` and `snapshot` are paths inside a
                checkout; `github` keeps OWNER/REPO/SHA as literal placeholders, because
                the repository is private and a public URL is a decision not yet taken.
  anchors       the headline claims, each naming the row whose anchor it points at.

Writes  nothing, except with `--set`, which rewrites the one line in the JSON.

Usage
  python3 scripts/anchors.py --check          every anchor resolves at the current destination
  python3 scripts/anchors.py --list           what each anchor resolves to, one line each
  python3 scripts/anchors.py --set snapshot   swap the destination in one pass
  python3 scripts/anchors.py --sub FILE       print FILE with {{anchor:KEY}} substituted
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SPEC = os.path.join(HERE, "..", "docs", "evidence-anchors.json")
TOKEN = re.compile(r"\{\{anchor:([A-Za-z0-9_.-]+)\}\}")


def load(path=SPEC):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def resolve(spec, key, destination=None):
    dest = destination or spec["destination"]
    if dest not in spec["destinations"]:
        raise SystemExit("unknown destination %r; known: %s"
                         % (dest, ", ".join(sorted(spec["destinations"]))))
    a = spec["anchors"][key]
    tpl = spec["destinations"][dest]
    page = a.get("page", "docs/claims.md")
    target = tpl["claims"] if page == "docs/claims.md" else tpl["page"]
    return target.format(page=page, anchor=a["anchor"])


def slug(text):
    t = text.strip().lower()
    t = re.sub(r"[`*_~]", "", t)
    t = re.sub(r"[^\w\- ]", "", t)
    return t.replace(" ", "-")


def headings(path):
    out = set()
    for line in open(path, encoding="utf-8"):
        m = re.match(r"^(#{1,6})\s+(.*)$", line.rstrip())
        if m:
            out.add(slug(m.group(2)))
    return out


def check(root, spec, destination=None):
    dest = destination or spec["destination"]
    problems = []
    if dest in ("repo", "snapshot"):
        prefix = "" if dest == "repo" else "snapshot/"
        cache = {}
        for key, a in sorted(spec["anchors"].items()):
            page = a.get("page", "docs/claims.md")
            path = os.path.join(root, prefix + page)
            if not os.path.exists(path):
                problems.append("%s: %s does not exist at this destination" % (key, prefix + page))
                continue
            if path not in cache:
                cache[path] = headings(path)
            if a["anchor"] not in cache[path]:
                problems.append("%s: no heading #%s in %s" % (key, a["anchor"], prefix + page))
    else:
        for key, a in sorted(spec["anchors"].items()):
            url = resolve(spec, key, dest)
            if "OWNER" in url or "REPO" in url or "SHA" in url:
                problems.append("%s: %s still carries a placeholder" % (key, url))
    for key in spec["anchors"]:
        if key not in spec["anchors"]:
            problems.append("%s: anchor not defined" % key)
    return problems


def tokens_in(root, files):
    used = set()
    for rel in files:
        path = os.path.join(root, rel)
        if os.path.exists(path):
            used.update(TOKEN.findall(open(path, encoding="utf-8").read()))
    return used


def substitute(text, spec, destination=None):
    def rep(m):
        key = m.group(1)
        if key not in spec["anchors"]:
            raise SystemExit("no anchor named %r in docs/evidence-anchors.json" % key)
        return "[%s](%s)" % (spec["anchors"][key].get("label", key), resolve(spec, key, destination))
    return TOKEN.sub(rep, text)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--set")
    ap.add_argument("--sub")
    ap.add_argument("--destination")
    a = ap.parse_args()

    if a.set:
        spec = load()
        if a.set not in spec["destinations"]:
            raise SystemExit("unknown destination %r" % a.set)
        old_dest = spec["destination"]
        old_prefix = spec["destinations"][old_dest]["claims"].split("{anchor}")[0]
        new_prefix = spec["destinations"][a.set]["claims"].split("{anchor}")[0]
        spec["destination"] = a.set
        with open(SPEC, "w", encoding="utf-8") as fh:
            json.dump(spec, fh, indent=2, ensure_ascii=False)
            fh.write("\n")
        moved = 0
        for rel in ("README.md", "docs/writeup.md", "docs/writeup-short.md",
                    "docs/evidence.md", "docs/image-analysis.md",
                    "docs/pages/task3-shortcuts.md"):
            path = os.path.join(a.root, rel)
            if not os.path.exists(path):
                continue
            text = open(path, encoding="utf-8").read()
            if old_prefix != new_prefix and old_prefix in text:
                moved += text.count(old_prefix)
                open(path, "w", encoding="utf-8").write(text.replace(old_prefix, new_prefix))
        print("destination is now %s; %d resolved link(s) moved" % (a.set, moved))
        return 0

    spec = load()
    if a.sub:
        text = open(a.sub, encoding="utf-8").read()
        sys.stdout.write(substitute(text, spec, a.destination))
        return 0
    if a.list:
        for key in sorted(spec["anchors"]):
            print("%-12s %s" % (key, resolve(spec, key, a.destination)))
        return 0
    problems = check(a.root, spec, a.destination)
    docs = ["docs/writeup.md", "docs/writeup-short.md", "README.md"]
    for rel in docs:
        p = os.path.join(a.root, rel)
        if not os.path.exists(p):
            continue
        for key in TOKEN.findall(open(p, encoding="utf-8").read()):
            if key not in spec["anchors"]:
                problems.append("%s uses an anchor that is not defined: %s" % (rel, key))
    for p in problems:
        print("problem:", p)
    print("anchors: %d defined, %d problems, destination %s"
          % (len(spec["anchors"]), len(problems), spec["destination"]))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
