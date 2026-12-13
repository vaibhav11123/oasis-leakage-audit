#!/usr/bin/env python3
"""The AI-use note's own count, asserted against the note and every document that quotes it.

`docs/ai-use.md` states its case count in words in its heading and enumerates one bold paragraph
per case. Four other documents quote that count in prose. Prose counts go stale silently: a fifth
case was added on 2026-12-13 and two quotations still said four until a reader caught it, and the
README said "four more" where the note held five.

The rule this check enforces has three parts, and the note's heading is the source of truth:
its heading count must equal the number of cases it actually enumerates, every sentence that
quotes the note must carry that same number, and every quoting document must quote it at least
once. A count that refers to some other set of cases is not this check's business and is left
alone.

    python3 scripts/check_aiuse_count.py        # exit 1 on any disagreement
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NOTE = "docs/ai-use.md"
QUOTERS = ["README.md", "docs/writeup.md", "docs/writeup-short.md", "docs/submission.md"]
WORDS = {w: i for i, w in enumerate(
    "one two three four five six seven eight nine ten".split(), start=1)}
WORDS_INV = {v: k for k, v in WORDS.items()}
HEAD_RE = re.compile(r"^#\s+AI use:\s+(one|two|three|four|five|six|seven|eight|nine|ten)\s+cases",
                     re.IGNORECASE)
QUOTE_RE = re.compile(r"\b(one|two|three|four|five|six|seven|eight|nine|ten)\s+(cases|more)\b",
                      re.IGNORECASE)
CASE_RE = re.compile(r"^\*\*[^*]+\.\*\*")
MENTIONS = ("ai-use note", "ai-use.md", "the note")


def sentences(line):
    return [s for s in re.split(r"(?<=[.;:])\s+", line) if s.strip()]


def main():
    note = os.path.join(ROOT, NOTE)
    if not os.path.exists(note):
        print("PROBLEM %s is missing; it is the source of the count" % NOTE)
        return 1
    with open(note, encoding="utf-8") as fh:
        lines = fh.read().splitlines()
    m = HEAD_RE.match(lines[0].strip()) if lines else None
    if not m:
        print("PROBLEM %s: the heading does not state the case count in words, as in" % NOTE)
        print('        "# AI use: five cases where the tool was wrong"')
        return 1
    want = WORDS[m.group(1).lower()]
    problems = []

    enumerated = sum(1 for ln in lines if CASE_RE.match(ln))
    if enumerated != want:
        problems.append("%s: the heading says %s cases and the note enumerates %d"
                        % (NOTE, WORDS_INV[want], enumerated))

    for rel in QUOTERS:
        path = os.path.join(ROOT, rel)
        if not os.path.exists(path):
            problems.append("%s: missing" % rel)
            continue
        with open(path, encoding="utf-8") as fh:
            quoted = 0
            for i, ln in enumerate(fh.read().splitlines(), start=1):
                for sent in sentences(ln):
                    low = sent.lower()
                    if not any(k in low for k in MENTIONS):
                        continue
                    for mm in QUOTE_RE.finditer(sent):
                        quoted += 1
                        n = WORDS[mm.group(1).lower()]
                        if n != want:
                            problems.append("%s:%d: quotes the note as %s %s, the note's heading "
                                            "says %s" % (rel, i, mm.group(1).lower(),
                                                         mm.group(2).lower(), WORDS_INV[want]))
            if not quoted:
                problems.append("%s: does not quote the note's case count anywhere" % rel)

    for p in problems:
        print("PROBLEM " + p)
    print("ai-use count: note heading %s cases, %d enumerated; %d document(s) checked; "
          "%d problem(s)" % (WORDS_INV[want], enumerated, len(QUOTERS), len(problems)))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
