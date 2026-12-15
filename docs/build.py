BREAK3 = False
BREAK5 = False
CONSTRUCTION_WIDTHS = [10, 15, 12, 15, 12, 8, 16, 12]
wide = False
import html as html_lib
import re, sys
src = sys.argv[1] if len(sys.argv) > 1 else 'writeup.md'
raw=open(src).read()
# {{anchor:KEY}} tokens become ordinary markdown links at the destination named in
# docs/evidence-anchors.json, so the printed PDF and the README point at one place.
try:
    import importlib.util as _ilu, os as _os
    _spec = _ilu.spec_from_file_location(
        "evidence_anchors",
        _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "scripts", "anchors.py"))
    _anchors = _ilu.module_from_spec(_spec); _spec.loader.exec_module(_anchors)
    _spec = _anchors.load()
    # A path destination cannot travel in a PDF: the renderer bakes an absolute file://
    # URI pointing at this machine, which resolves for nobody else. So while the
    # destination is a path, the caption carries the anchor's label as plain text and
    # prints no link; the moment the destination is a URL, the same tokens become links.
    # Leg one: inside the document. Every token becomes an internal jump to the evidence
    # appendix, generated below from the same CSV. That works with no destination, no
    # network and no permission from anyone.
    import re as _re
    raw = _re.sub(r"\{\{anchor:([A-Za-z0-9_.-]+)\}\}",
                  lambda m: "[%s](#evidence-%s)" % (
                      _spec["anchors"][m.group(1)].get("label", m.group(1)), m.group(1)), raw)
except Exception as _exc:
    raise SystemExit("anchor substitution failed: %s" % _exc)
md=raw.split('\n')
html=['<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="style.css"></head><body>']
def inline(t):
    # Render simple single-backtick spans without treating their contents as emphasis.
    parts = re.split(r'(`[^`]+`)', t)
    for i in range(1, len(parts), 2):
        parts[i] = '<code>' + html_lib.escape(parts[i][1:-1]) + '</code>'
    for i in range(0, len(parts), 2):
        parts[i] = emphasis(link(parts[i]))
    return ''.join(parts)

def link(t):
    return re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2">\1</a>', t)

def emphasis(t):
    t=re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',t)
    t=re.sub(r'(?<!\*)\*([^*]+?)\*(?!\*)',r'<em>\1</em>',t)
    return t
i=0
while i < len(md):
    line=md[i]
    if line.startswith('# '):
        html.append(f'<h1>{inline(line[2:])}</h1>'); i+=1; continue
    if line.startswith('### '):
        html.append(f'<h3>{inline(line[4:])}</h3>'); i+=1; continue
    m_img = re.match(r'!\[([^\]]*)\]\(([^)]+)\)(?:\{w=(\d+)\})?\s*$', line)
    if m_img:
        alt, src, width = m_img.group(1), m_img.group(2), m_img.group(3)
        # A figure is placed by the document that names it, at the width the stylesheet sets,
        # so every canvas in a document is the same width and none of them is scaled by hand.
        style = ' style="width:%s%%"' % width if width else ""
        html.append('<figure><img class="fig" src="%s" alt="%s"%s><figcaption>%s</figcaption></figure>'
                    % (src, html_lib.escape(alt), style, inline(alt)))
        i += 1
        continue
    if line.startswith('- '):
        items=[]
        while i < len(md) and md[i].startswith('- '):
            items.append(md[i][2:]); i+=1
            while i < len(md) and md[i].startswith('  ') and md[i].strip():
                items[-1] += ' ' + md[i].strip(); i+=1
        html.append('<ul>' + ''.join(f'<li>{inline(t)}</li>' for t in items) + '</ul>'); continue
    if line.startswith('## '):
        h=line[3:]
        if (h.startswith('3.') and BREAK3) or (h.startswith('5.') and BREAK5):
            html.append('<div style="page-break-before: always;"></div>')
        html.append(f'<h2>{inline(h)}</h2>'); i+=1; continue
    if line.startswith('|'):
        rows=[]
        while i < len(md) and md[i].startswith('|'):
            rows.append(md[i]); i+=1
        cells=[[c.strip() for c in r.strip('|').split('|')] for r in rows]
        cells=[c for c in cells if not all(set(x) <= set('-: ') for x in c)]
        cls = ' class="construction"' if wide else ''
        html.append(f'<table{cls}>')
        for j,row in enumerate(cells):
            tag='th' if j==0 else 'td'
            html.append('<tr>'+''.join(f'<{tag}>{inline(c)}</{tag}>' for c in row)+'</tr>')
        html.append('</table>'); wide=False; continue
    if line.strip() == '<!--table:construction-->':
        wide=True; i+=1; continue
    if line.strip() == '<!--break-->':
        html.append('<div style="page-break-before: always;"></div>'); i+=1; continue
    if not line.strip():
        i+=1; continue
    # paragraph: join consecutive non-empty, non-structural lines
    buf=[line]
    i+=1
    while i < len(md) and md[i].strip() and not md[i].startswith(('#','|')):
        buf.append(md[i]); i+=1
    html.append(f'<p>{inline(" ".join(buf))}</p>')
# The appendix is on by default. Pass a fourth argument "no-appendix" for a copy that
# stands alone at a fixed length, such as the three-page submission copy.
APPENDIX = not (len(sys.argv) > 3 and sys.argv[3] == "no-appendix")
_ap = html.append if APPENDIX else (lambda *a, **k: None)

# ---- evidence appendix: generated here, never stored, so it cannot drift from the CSV
import csv as _csv
def _rows_for(label):
    ids = _re.findall(r"[A-Z]+\d+", label)
    if not ids:
        return []
    first = ids[0]
    out = [first]
    if len(ids) > 1:
        pre = _re.match(r"[A-Z]+", first).group(0)
        a = int(first[len(pre):]); b = int(ids[1][len(pre):])
        out = ["%s%02d" % (pre, n) for n in range(a, b + 1)]
    return out

def _kind(row):
    prov = (row.get("provenance") or "").strip().lower()
    sk = (row.get("source_kind") or "").strip().lower()
    if prov.startswith("path"):
        return "verified: a path in this tree"
    if prov.startswith("archive"):
        return "verified: a run package listed in provenance/archives.txt"
    if prov.startswith("unverified") or sk == "quoted":
        return "quoted: reported by a run whose outputs are not here"
    if "declared" in prov or "not run" in prov:
        return "declared, not run"
    return "unsupported: no artefact behind it" if not prov else prov

# ---- the three checks, computed from the tree rather than declared
import glob as _glob, json as _json
_ROOT = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..")
_CHECKS = _json.load(open(_os.path.join(_ROOT, "docs", "evidence-checks.json"), encoding="utf-8"))
_ASSERT = {}
for _f in sorted(_glob.glob(_os.path.join(_ROOT, "experiments", "*", "fig*.py"))):
    _txt = open(_f, encoding="utf-8", errors="ignore").read()
    for _cid in set(_re.findall(r'"([LTVCPMNIDOSEFX]\d{2})"', _txt)):
        _ASSERT.setdefault(_cid, []).append(_os.path.basename(_f))

def _check_marks(row):
    cid = (row.get("claim_id") or "").strip()
    a = _ASSERT.get(cid)
    rerun = (row.get("source_kind") or "").strip() == "regenerated"
    rec = _CHECKS["reconstruction"].get(cid)
    parts = []
    parts.append("assertion: yes (%s)" % ", ".join(sorted(set(a))) if a else "assertion: no")
    parts.append("clean rerun: yes" if rerun else "clean rerun: no")
    parts.append("independent reconstruction: yes, of %s (%s)" % (rec["scope"], rec["artefact"])
                 if rec else "independent reconstruction: no")
    return "; ".join(parts)

_CSV = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "claims", "claim_table.csv")
_ROWS = {r["claim_id"].strip(): r for r in _csv.DictReader(open(_CSV, newline="", encoding="utf-8"))}
_ap('<div style="page-break-before: always;"></div>')
_ap('<h1 id="evidence-appendix">Evidence appendix</h1>')
_ap('<p>Every headline claim in this document, with the row it comes from and what kind of '
            'evidence that row is. Generated at build time from <code>claims/claim_table.csv</code>; '
            'nothing here is stored, so it cannot drift from the table. Three kinds of row appear: '
            '<strong>verified</strong>, where a path in this repository holds the artefact; '
            '<strong>quoted</strong>, where the number comes from a run whose outputs are not here; and '
            '<strong>declared, not run</strong>, where a method was designed and no result exists. '
            'What was done to check each number is a second, separate axis, and every row carries its '
            'own three marks: <strong>assertion</strong>, whether a figure script asserts the value it '
            'draws; <strong>clean rerun</strong>, whether running the command regenerates the number; and '
            '<strong>independent reconstruction</strong>, whether a rebuild from the written description '
            'reaches the same answer. A row with an assertion and no rerun is a weaker claim than one '
            'with both, and the marks print separately so the difference is visible.</p>')
for _key in sorted(_spec["anchors"]):
    _a = _spec["anchors"][_key]
    _ap('<a name="evidence-%s"></a><h2>%s</h2>'
                % (_key, html_lib.escape(_a.get("label", _key))))
    for _cid in _rows_for(_a.get("label", "")):
        _r = _ROWS.get(_cid)
        if _r is None:
            _ap('<p><strong>%s</strong>: this row is not in claims/claim_table.csv.</p>' % _cid)
            continue
        _ap('<p><strong>%s</strong> &middot; %s<br>'
                    'Cohort: %s. Denominator: %s.<br>'
                    'Estimate: %s. Interval: %s.<br>'
                    'Source: %s (%s). Backing: %s.<br>Checks: %s.</p>'
                    % (html_lib.escape(_cid),
                       html_lib.escape((_r.get("outcome") or "").strip()),
                       html_lib.escape((_r.get("cohort") or "").strip()),
                       html_lib.escape((_r.get("denominator") or "").strip()),
                       html_lib.escape((_r.get("estimate") or "").strip()),
                       html_lib.escape((_r.get("interval") or "").strip() or "none reported"),
                       html_lib.escape((_r.get("source_run") or "").strip() or "not named"),
                       html_lib.escape((_r.get("source_kind") or "").strip() or "not stated"),
                       html_lib.escape(_kind(_r)),
                       html_lib.escape(_check_marks(_r))))
_ap('</body></html>')
open(sys.argv[2] if len(sys.argv) > 2 else src.replace('.md','.html'),'w').write('\n'.join(html))
print("built")
