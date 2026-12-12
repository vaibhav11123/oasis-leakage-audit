#!/usr/bin/env python3
"""Check that every number in the paper has a row in claim_table.csv.

Extracts numeric tokens from the write-up, normalises them (commas dropped,
leading '+', trailing punctuation), and looks each one up in the table's
estimate, interval, denominator, cohort and note fields. Prints any token with
no row behind it and exits non-zero if there is one.

Numbers that belong to a citation are not claims and are not looked up: DOI
strings, a volume(issue):pages reference, and the year that follows one are
blanked before the body is tokenised. That is why 10.1038/s41598-026-77108-1
contributes nothing to the count.

    python scripts/check_coverage.py [--writeup PATH] [--table PATH]
"""
import argparse, csv, re, sys

def norm(t):
    t = t.replace(',', '').replace('+', '')
    if t.startswith('.'):
        t = '0' + t
    return t.lower().rstrip('.')

SKIP = re.compile(r'(?:arXiv\s*|sha|v|V)(\d+(?:[.,]\d+)*)')

# Numbers that belong to a citation or an identifier rather than to the argument: a
# DOI string, a volume(issue):pages reference and its trailing year, and an OpenNeuro
# accession. No claim row should ever carry one of these, so the body pass blanks them
# before tokenising. The accession is here because `ds004712` names a dataset and a row
# asserting its digits would be nonsense, not because the digits are inconvenient.
CITE = re.compile(r'''
      10\.\d{4,}/[^\s,;)]+                          # DOI
    | \b\d+\s*\(\d+\)\s*:\s*\d+(?:\s*,\s*\d{4})?    # vol(issue):pages[, year]
    | \b\d{1,3}:\d{3,}(?:\s*,\s*\d{4})?              # vol:pages[, year]
    | \bds\d{6}\b                                  # OpenNeuro accession, ds + six digits
''', re.I | re.X)

def tokens(text, drop_citations=False):
    out = []
    if drop_citations:
        text = CITE.sub(lambda m: ' ' * len(m.group(0)), text)
    for m in re.finditer(r'\d+(?:[.,]\d+)*(?:e-?\d+)?', text):
        t = m.group(0)
        if drop_citations:
            before = text[max(0, m.start() - 6):m.start()]
            if re.search(r'arXiv\s*$', before) or re.search(r'sha$', before):
                continue
            if re.fullmatch(r'\d{4}\.\d{4,5}', t):   # arXiv identifier
                continue
        out.append(t)
    return out

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--writeup', default='docs/writeup.md')
    p.add_argument('--table', default='claim_table.csv')
    a = p.parse_args()
    text = open(a.writeup, encoding='utf-8').read()
    rows = list(csv.DictReader(open(a.table, encoding='utf-8')))
    blob = ' '.join(' '.join(r.values()) for r in rows)
    have = set(norm(t) for t in tokens(blob))
    # a value like 86,437 is also written 86437 in the table
    have |= set(h.replace(',', '') for h in have)
    missing = []
    for t in tokens(text, drop_citations=True):
        n = norm(t)
        if n not in have and n.replace(',', '') not in have:
            missing.append(t)
    print(f'{len(rows)} rows; {len(set(missing))} distinct numeric tokens with no row')
    for t in sorted(set(missing), key=lambda x: -len(x))[:40]:
        print('  MISSING', t)
    return 1 if missing else 0

if __name__ == '__main__':
    sys.exit(main())
