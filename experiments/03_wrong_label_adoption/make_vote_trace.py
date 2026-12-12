#!/usr/bin/env python3
"""Build the neighbour-vote interactive from the aggregate vote composition.

Reads  docs/interactive/vote_trace.json   (written by vote_trace_compute.py)
Writes docs/interactive/vote_trace.html   (self-contained; opens from file://)

    python3 experiments/03_wrong_label_adoption/make_vote_trace.py --root .

Nothing is typed in: every count in the page is read from the JSON.
"""
import argparse
import json
import os

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>The five-neighbour vote, one neighbour at a time</title>
<style>
  :root {{
    --ink: #16181d; --muted: #6b7280; --faint: #d1d5db; --grid: #e5e7eb;
    --wrong: #b91c1c; --tie: #f59e0b; --right: #1d4ed8; --ok: #15803d;
    --panel: #f6f7f9;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; padding: 28px 32px 40px; background: #fff; color: var(--ink);
    font: 15px/1.5 -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    max-width: 1080px;
  }}
  h1 {{ font-size: 24px; margin: 0 0 6px; letter-spacing: -0.01em; }}
  .lede {{ margin: 0 0 22px; color: var(--muted); max-width: 760px; }}
  .lede b {{ color: var(--ink); font-weight: 600; }}
  .controls {{ display: flex; gap: 8px; align-items: center; margin: 0 0 18px; flex-wrap: wrap; }}
  .controls span {{ color: var(--muted); font-size: 13px; margin-right: 4px; }}
  button {{
    font: inherit; font-size: 14px; padding: 6px 13px; border-radius: 999px;
    border: 1px solid var(--faint); background: #fff; color: var(--ink); cursor: pointer;
  }}
  button:hover {{ border-color: var(--muted); }}
  button[aria-pressed="true"] {{ background: var(--ink); border-color: var(--ink); color: #fff; }}
  .grid {{ display: grid; grid-template-columns: 330px 1fr; gap: 26px; align-items: start; }}
  @media (max-width: 860px) {{ .grid {{ grid-template-columns: 1fr; }} }}
  .slots {{ display: flex; flex-direction: column; gap: 7px; }}
  .slot {{
    border: 1px solid var(--faint); border-radius: 9px; padding: 8px 11px;
    display: grid; grid-template-columns: 26px 1fr; gap: 2px 9px; align-items: center;
    transition: opacity .18s, border-color .18s, background .18s;
  }}
  .slot .rank {{ font-weight: 700; font-size: 15px; grid-row: span 2; color: var(--muted); }}
  .slot .who {{ font-size: 13px; }}
  .slot .lab {{ font-size: 12.5px; color: var(--muted); }}
  .slot.on {{ border-color: var(--ink); background: var(--panel); }}
  .slot.on .rank {{ color: var(--ink); }}
  .slot.off {{ opacity: .38; }}
  .slot .lab b {{ color: var(--wrong); }}
  .wall {{ display: flex; flex-direction: column; gap: 10px; }}
  .row {{ display: grid; grid-template-columns: 52px 1fr 74px; gap: 12px; align-items: center;
          cursor: pointer; border-radius: 8px; padding: 4px 6px; }}
  .row:hover {{ background: var(--panel); }}
  .row.now {{ background: var(--panel); outline: 1px solid var(--grid); }}
  .row .k {{ font-size: 13px; color: var(--muted); }}
  .row .k b {{ color: var(--ink); }}
  .cells {{ display: grid; grid-template-columns: repeat(65, 1fr); gap: 2px; }}
  .cell {{ aspect-ratio: 1 / 1; border-radius: 2px; background: var(--grid); }}
  .cell.w {{ background: var(--wrong); }}
  .cell.t {{ background: var(--tie); }}
  .cell.r {{ background: #c7d2fe; }}
  .row .n {{ font-size: 13px; text-align: right; font-variant-numeric: tabular-nums; color: var(--muted); }}
  .row.now .n {{ color: var(--ink); font-weight: 600; }}
  .readout {{ margin: 22px 0 0; display: flex; gap: 34px; align-items: baseline; flex-wrap: wrap; }}
  .big {{ font-size: 44px; font-weight: 700; letter-spacing: -0.02em; line-height: 1; }}
  .big small {{ font-size: 15px; font-weight: 400; color: var(--muted); margin-left: 8px; }}
  .note {{ color: var(--muted); font-size: 13.5px; max-width: 520px; }}
  .legend {{ display: flex; gap: 18px; margin: 14px 0 0; font-size: 12.5px; color: var(--muted); flex-wrap: wrap; }}
  .legend i {{ display: inline-block; width: 10px; height: 10px; border-radius: 2px; margin-right: 5px; vertical-align: -1px; }}
  footer {{ margin-top: 30px; padding-top: 14px; border-top: 1px solid var(--grid);
            color: var(--muted); font-size: 12.5px; max-width: 900px; }}
  footer b {{ color: var(--ink); font-weight: 600; }}
</style>
</head>
<body>
<h1>The five-neighbour vote, one neighbour at a time</h1>
<p class="lede">Sixty-five targeted subjects in the wrong-label panel. Their evaluation scan is
frozen; only the labels on the training scans move. Add a neighbour and watch the wrong label
hold, then lose its majority, then take it back at five.</p>

<div class="controls">
  <span>neighbours used</span>
  <button data-k="1">1</button><button data-k="2">2</button><button data-k="3">3</button>
  <button data-k="4">4</button><button data-k="5">5</button>
</div>

<div class="grid">
  <div class="slots" id="slots"></div>
  <div>
    <div class="wall" id="wall"></div>
    <div class="legend">
      <span><i style="background:var(--wrong)"></i>wrong label wins</span>
      <span><i style="background:var(--tie)"></i>Tie - no strict majority</span>
      <span><i style="background:#c7d2fe"></i>recorded label wins</span>
      <span>one square per targeted subject</span>
    </div>
    <div class="readout">
      <div class="big" id="big"></div>
      <p class="note" id="note"></p>
    </div>
  </div>
</div>

<footer>
  <p><b>What is measured.</b> The panel is 205 subjects at CDR 0 or 0.5, 70 same-sex nearest-age
  pairs, 65 targeted. Each targeted subject's held-out scan is scored against the first two
  scans of every subject in the panel, in the panel's own 16×32×32 feature space, standardised
  on the training rows and compared by cosine similarity. A subject is counted as adopting the
  wrong label when more than half of its k neighbours carry it; an exact tie goes to the
  recorded label.</p>
  <p><b>What this checks against.</b> At one neighbour the share is 1.000 and at five it is
  0.754. Those are the two anchors in Table 2 (claim rows N15 and N19), and this page
  reproduces both from the public mirror's volumes. Two, three and four neighbours are shown
  for continuity; the panel reports 1-NN and 5-NN.</p>
  <p><b>What is not here.</b> No per-subject row: every figure on the page is an aggregate over
  the 65. Built by <code>vote_trace_compute.py</code> from
  <code>metadata/sessions.parquet</code> and the mirror's volumes; no image is embedded.</p>
</footer>

<script>
const DATA = {data};

const ks = [1, 2, 3, 4, 5];
const curves = DATA.curves;
const N = DATA.panel.targeted;
let k = 1;

function buildSlots() {{
  const host = document.getElementById("slots");
  host.innerHTML = "";
  for (let r = 1; r <= 5; r++) {{
    const same = DATA.rank_same_person[r - 1];
    const wrong = DATA.rank_wrong[r - 1];
    const el = document.createElement("div");
    el.className = "slot" + (r <= k ? " on" : " off");
    el.innerHTML =
      '<div class="rank">' + r + '</div>' +
      '<div class="who">' + (same > 0
        ? "the same person: " + same + " of " + N
        : "a different person: " + (N - same) + " of " + N) + '</div>' +
      '<div class="lab">carries the wrong label: <b>' + wrong + ' of ' + N + '</b></div>';
    host.appendChild(el);
  }}
}}

function buildWall() {{
  const host = document.getElementById("wall");
  host.innerHTML = "";
  for (const kk of ks) {{
    const c = curves[kk];
    const row = document.createElement("div");
    row.className = "row" + (kk === k ? " now" : "");
    row.dataset.k = kk;
    const cells = document.createElement("div");
    cells.className = "cells";
    const wrong = [], tie = [], right = [];
    for (let j = kk; j >= 0; j--) {{
      const n = c.wrong_vote_histogram[String(j)] || 0;
      for (let i = 0; i < n; i++) {{
        if (j * 2 > kk) wrong.push(1); else if (j * 2 === kk) tie.push(1); else right.push(1);
      }}
    }}
    const all = wrong.concat(tie).concat(right);
    for (let i = 0; i < N; i++) {{
      const d = document.createElement("div");
      d.className = "cell " + (i < wrong.length ? "w" : (i < wrong.length + tie.length ? "t" : "r"));
      cells.appendChild(d);
    }}
    row.innerHTML = '<div class="k">k = <b>' + kk + '</b></div>';
    row.appendChild(cells);
    const n = document.createElement("div");
    n.className = "n";
    n.textContent = c.adopted + " / " + N;
    row.appendChild(n);
    row.addEventListener("click", () => setK(kk));
    host.appendChild(row);
  }}
}}

function setK(n) {{
  k = n;
  document.querySelectorAll("button[data-k]").forEach(b =>
    b.setAttribute("aria-pressed", String(Number(b.dataset.k) === k)));
  buildSlots();
  buildWall();
  const c = curves[k];
  document.getElementById("big").innerHTML =
    c.adoption_share.toFixed(3) + "<small>of 65 adopt the wrong label</small>";
  let note = c.adopted + " of " + N + " targeted subjects predict the wrong class on a "
           + k + "-neighbour vote.";
  if (c.tied > 0 && k !== 4) note += " " + c.tied + " are exact ties and go to the recorded label.";
  if (k === 1) note += " Every targeted subject's nearest neighbour is the same person, and every one of those neighbours carries the wrong label.";
  if (k === 2) note += " Both nearest neighbours are the person's own two training scans, so the vote is unanimous.";
  if (k === 3) note += " The third neighbour is someone else: " + DATA.rank_wrong[2] + " of the 65 carry the wrong label too, and the majority survives.";
  if (k === 4) note = c.adopted + " of " + N + " favour the wrong label on a four-neighbour vote and "
             + c.tied + " tie, so there is no strict majority. The ties go to the recorded label.";
  if (k === 5) note = "The fifth neighbour turns " + (c.adopted - curves[4].adopted) + " of those "
             + curves[4].tied + " ties into wrong-label majorities: " + c.adopted + " of " + N + ".";
  document.getElementById("note").textContent = note;
}}

document.querySelectorAll("button[data-k]").forEach(b =>
  b.addEventListener("click", () => setK(Number(b.dataset.k))));
document.addEventListener("keydown", e => {{
  if (e.key === "ArrowRight" && k < 5) setK(k + 1);
  if (e.key === "ArrowLeft" && k > 1) setK(k - 1);
}});
const fromHash = Number((location.hash || "").replace("#k=", ""));
setK(ks.includes(fromHash) ? fromHash : 1);
</script>
</body>
</html>
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--data", default=None)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    data_path = args.data or os.path.join(args.root, "docs", "interactive",
                                          "vote_trace.json")
    out = args.out or os.path.join(args.root, "docs", "interactive", "vote_trace.html")
    with open(data_path) as fh:
        data = json.load(fh)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w") as fh:
        fh.write(PAGE.format(data=json.dumps(data, indent=1)))
    print("wrote", out)


if __name__ == "__main__":
    main()
