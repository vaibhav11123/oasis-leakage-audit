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
    _tpl = _spec["destinations"][_spec["destination"]]["claims"]
    if _tpl.startswith("http"):
        raw = _anchors.substitute(raw, _spec)
    else:
        import re as _re
        raw = _re.sub(r"\{\{anchor:([A-Za-z0-9_.-]+)\}\}",
                      lambda m: _spec["anchors"][m.group(1)].get("label", m.group(1)), raw)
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
html.append('</body></html>')
open(sys.argv[2] if len(sys.argv) > 2 else src.replace('.md','.html'),'w').write('\n'.join(html))
print("built")
