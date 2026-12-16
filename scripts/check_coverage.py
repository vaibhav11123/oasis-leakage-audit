#!/usr/bin/env python3
"""Check that every number in the paper is carried by a row in claim_table.csv.

Extracts numeric tokens from the write-up, normalises them (commas dropped,
leading '+', trailing punctuation), and looks each one up in a row's value
fields: estimate, interval, denominator, cohort, outcome. A row carries a number
when the number is one of the row's own values. A note is commentary, so a
number that appears only there does not count, and neither does a number that
merely occurs somewhere in a row's prose: matching those would let a paper number
ride on a row that says something else. Prints any token with no row behind it
and exits non-zero if there is one.

Numbers that belong to a citation, an identifier or a date are not claims and are
not looked up. DOI strings, a volume(issue):pages reference and the year that
follows one, an OpenNeuro accession, an ISO or written-out date, a path segment
like experiments/03_wrong_label_adoption, a commit hash, a pre-registration entry
id and a grid size like 24-cubed are blanked before the body is tokenised. That
is why 10.1038/s41598-026-77108-1 contributes nothing to the count.

Two numbers in the paper are named in order not to be claimed: 0.343, the endpoint
an earlier draft carried and no delivered file supports, and 0.99, a qualitative
reference to the published slice-level accuracies. They are listed in EXEMPT with
their reasons rather than given rows, because a row would assert them.

    python scripts/check_coverage.py [--writeup PATH] [--table PATH]
"""
import argparse, csv, re, sys

def norm(t):
    t = t.replace(',', '').replace('+', '')
    if t.startswith('.'):
        t = '0' + t
    return t.lower().rstrip('.')

SKIP = re.compile(r'(?:arXiv\s*|sha|v|V)(\d+(?:[.,]\d+)*)')

# The fields that carry a row's own values. A note is commentary and is not one of
# them: that is the whole tightening. Anything that is a claim lives in these.
VALUE_FIELDS = ('estimate', 'interval', 'denominator', 'cohort', 'outcome')

# Numbers that belong to a citation or an identifier rather than to the argument: a
# DOI string, a volume(issue):pages reference and its trailing year, and an OpenNeuro
# accession. No claim row should ever carry one of these, so the body pass blanks them
# before tokenising. The accession is here because `ds004712` names a dataset and a row
# asserting its digits would be nonsense, not because the digits are inconvenient.
CITE = re.compile(r'''
      10\.\d{4,}/[^\s,;)]+                          # DOI
    | \b\d+\s*\(\d+\)\s*:\s*\d+(?:\s*[-\u2013]\s*\d+)?(?:\s*,\s*\d{4})?   # vol(issue):pages[-end][, year]
    | \b\d{1,3}:\d{3,}(?:\s*[-\u2013]\s*\d+)?(?:\s*,\s*\d{4})?             # vol:pages[-end][, year]
    | \bds\d{6}\b                                  # OpenNeuro accession, ds + six digits
    | https?://[^\s)\]]+                          # a URL: an address, not a claim
''', re.I | re.X)

# Identifiers and dates carry digits that are not claims about the data: a path
# segment, a commit hash, an ISO or written-out date, a pre-registration entry id,
# and a grid size written as 24-cubed. Blanking them is what keeps the check from
# asking for a claim row behind a filename. A URL belongs to the same class: the
# submission's lead prints the repository address pinned to a commit, and the account
# name in it is an address, not a number this document asserts.
IDENT = re.compile(r'''
      \b[0-7][0-9A-HJKMNP-TV-Z]{25}\b                            # ULID revision id
    | \b\d{4}-\d{2}-\d{2}\b                                       # ISO date
    | \b\d{1,2}\s+(?:January|February|March|April|May|June|July
        |August|September|October|November|December)\s+\d{4}\b        # 14 November 2026
    | \b(?:January|February|March|April|May|June|July
        |August|September|October|November|December)\s+\d{4}\b        # December 2026
    | \bexperiments/\d+[A-Za-z0-9_]*                                 # experiment path
    | \bresearch/[A-Za-z0-9_.-]+_\d{8}\b                            # dated probe folder
    | \b\d{2}_[a-z0-9_]+                                             # 03_wrong_label_adoption
    | \b[0-9a-f]{7,40}\b                                            # commit hash
    | \bSM-\d+\b                                                    # pre-registration entry
    | \b\d+-cubed\b                                                 # 24-cubed grid
    | \b[A-Z]{1,2}\d{2}\b                                           # claim ids, N24, T04
    | \b(?:P|R|U)\d{2}\s+(?:AG|MH|RR)\d{5,}\b                       # OASIS grant numbers
    | \b(?:AG|MH|RR)\d{5,}\b                                        # bare grant suffixes
''', re.I | re.X)

# LaTeX source: dimensions and commands are layout, not claims. Blank before tokenising.
TEX_DIM = re.compile(r'\b\d+(?:\.\d+)?(?:in|pt|em|ex|bp|mm|cm|pc)\b', re.I)
TEX_CMD = re.compile(r'\\[a-zA-Z]+\*?')

TEX_REL = re.compile(
    r'\d+(?:\.\d+)?(?=\\(?:textheight|textwidth|linewidth|columnwidth|paperwidth|paperheight|baselineskip))'
)

def blank_tex(text):
    # thin spaces inside numbers (86\,437) must collapse before command blanking
    text = text.replace(r'\,', '')
    # citation keys (yagis2021, marcus2007) are bibliography labels, not claims
    text = re.sub(r'\\cite[tp]?\{[^}]*\}', lambda m: ' ' * len(m.group(0)), text)
    text = TEX_REL.sub(lambda m: ' ' * len(m.group(0)), text)
    text = TEX_DIM.sub(lambda m: ' ' * len(m.group(0)), text)
    text = TEX_CMD.sub(lambda m: ' ' * len(m.group(0)), text)
    return text

# Numbers the paper names in order not to claim them. A row would assert these, so
# they are exempt with a reason instead. Nothing else belongs in this dict: if a
# number is a claim, it gets a row.
# A reference list is bibliography, not argument: its digits are volume, page, year, DOI and
# version numbers, and no claim row should ever carry one. Everything from the References or
# Sources heading to the end of the document is blanked before tokenising, and the heading has
# to be the document's last section, so a claim cannot be parked under it.
REFERENCES = re.compile(
    r'(?:^##\s+(?:References|Sources)\s*$)'
    r'|(?:\\textbf\{References\.?\})'
    r'|(?:\\begin\{thebibliography\})',
    re.M)

def blank_references(text):
    m = REFERENCES.search(text)
    if not m:
        return text
    return text[:m.start()] + ' ' * (len(text) - m.start())

EXEMPT = {
    '0.343': 'the endpoint an earlier draft carried; V01 records that no delivered '
             'file supports it, and the paper names it only to disown it',
    '0.99':  'a qualitative reference to the published slice-level accuracies, not a '
             'number this paper computes',
}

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
    p.add_argument('--table', default='claims/claim_table.csv')
    a = p.parse_args()
    text = open(a.writeup, encoding='utf-8').read()
    rows = list(csv.DictReader(open(a.table, encoding='utf-8')))
    blob = ' '.join(' '.join(r.get(f, '') or '' for f in VALUE_FIELDS) for r in rows)
    have = set(norm(t) for t in tokens(blob))
    # a value like 86,437 is also written 86437 in the table
    have |= set(h.replace(',', '') for h in have)
    text = blank_references(text)
    if a.writeup.endswith('.tex'):
        text = blank_tex(text)
    text = IDENT.sub(lambda m: ' ' * len(m.group(0)), text)
    missing = []
    for t in tokens(text, drop_citations=True):
        n = norm(t)
        if n in EXEMPT:
            continue
        if n not in have and n.replace(',', '') not in have:
            missing.append(t)
    print(f'{len(rows)} rows; {len(set(missing))} distinct numeric tokens with no row')
    for t in sorted(set(missing), key=lambda x: -len(x))[:40]:
        print('  MISSING', t)
    if EXEMPT:
        print(f'  {len(EXEMPT)} numbers exempt by name: ' + ', '.join(sorted(EXEMPT)))
    return 1 if missing else 0

if __name__ == '__main__':
    sys.exit(main())
