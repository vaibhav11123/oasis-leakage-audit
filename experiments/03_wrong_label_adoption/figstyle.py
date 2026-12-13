"""The repository's figure language, in one place.

Every README figure imports from here, so a set of them reads as a set: one palette, one
type scale, one baseline step, one acquisition tile, one label tag, and no matplotlib
defaults anywhere a reader can see them.

The tile is a drawn schematic, not a slice. No image data ships with this repository and
none is implied: the outline is one path, reused at every size, with a faint interior tone
so it reads as an image rather than as a pictogram.
"""
from __future__ import annotations

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path
from matplotlib.patches import PathPatch

# ---------------------------------------------------------------- palette
INK = "#16181d"
MUTED = "#6b7280"
RULE = "#e3e0d8"
GROUND = "#fbfaf7"
TILE_FACE = "#eeece5"
TILE_EDGE = "#a9a59b"
NAVY = "#1f3a5f"
AMBER = "#e8a33d"          # the only colour that means "deliberately changed"
AMBER_EDGE = "#8f5a10"
AMBER_INK = "#4a2c04"

# ---------------------------------------------------------------- type scale
# One size per role, the same in every figure. `value` is for a number a reader is meant
# to compare across a row; `display` is the finding sentence and appears once per figure.
SCALE = {
    "display": 13.2,
    "value": 14.5,
    "title": 9.6,
    "body": 8.4,
    "label": 7.2,
    "footer": 6.9,
    "mono": 6.9,
}

# One baseline step, in canvas units. Every text baseline and rule in a figure sits on a
# multiple of it, so the vertical rhythm is the same from figure to figure.
STEP = 1.6
ROW_PITCH = 14.0

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.monospace": ["DejaVu Sans Mono"],
    "text.color": INK,
    "axes.edgecolor": RULE,
    "axes.labelcolor": INK,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.spines.left": False,
    "axes.spines.bottom": False,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "xtick.major.size": 0,
    "ytick.major.size": 0,
    "legend.frameon": False,
    "figure.dpi": 110,
    "savefig.dpi": 220,
    "hatch.linewidth": 0.0,
})


def canvas(width_units=92.0, height_units=66.0, inch_width=9.2):
    """A figure whose data units are a fixed canvas, so positions are portable."""
    fig = plt.figure(figsize=(inch_width, inch_width * height_units / width_units))
    fig.patch.set_facecolor(GROUND)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, width_units)
    ax.set_ylim(0, height_units)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax


def snap(y):
    """Nearest baseline multiple."""
    return round(y / STEP) * STEP


# ---------------------------------------------------------------- the acquisition tile
# One mid-sagittal outline, anterior to the left, drawn once and reused at every size.
_OUTLINE = [
    (0.055, 0.430), (0.048, 0.578), (0.100, 0.740), (0.220, 0.862), (0.380, 0.920),
    (0.550, 0.922), (0.700, 0.882), (0.820, 0.800), (0.900, 0.680), (0.940, 0.540),
    (0.900, 0.452), (0.868, 0.396),
    (0.884, 0.318), (0.806, 0.236), (0.726, 0.256), (0.700, 0.336),
    (0.662, 0.205), (0.620, 0.120), (0.560, 0.100), (0.528, 0.180), (0.500, 0.256),
    (0.440, 0.205), (0.360, 0.190), (0.280, 0.218), (0.180, 0.262), (0.108, 0.338),
]
_SULCI = [
    [(0.14, 0.62), (0.26, 0.76), (0.42, 0.83), (0.58, 0.83), (0.72, 0.78), (0.82, 0.68)],
    [(0.30, 0.42), (0.42, 0.48), (0.54, 0.46)],
]


def _fit(points, pad=0.02):
    """Scale the drawing to fill its box, preserving aspect, so every size is centred."""
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    span = max(x1 - x0, y1 - y0)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    half = span / 2
    lo, hi = 0.5 - half - pad, 0.5 + half + pad
    return [((x - cx) / (2 * half) + 0.5, (y - cy) / (2 * half) + 0.5) for x, y in points]


_OUTLINE_FIT = _fit(_OUTLINE)
_SULCI_FIT = [_fit(s) for s in _SULCI]


def _smooth(points, closed):
    """Catmull-Rom through the points, as cubic Beziers."""
    n = len(points)
    p = ([points[-1]] + list(points) + [points[0], points[1]]) if closed else \
        ([points[0]] + list(points) + [points[-1]])
    verts = [points[0]]
    codes = [Path.MOVETO]
    for i in range(n if closed else n - 1):
        p0, p1, p2, p3 = p[i], p[i + 1], p[i + 2], p[i + 3]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6.0, p1[1] + (p2[1] - p0[1]) / 6.0)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6.0, p2[1] - (p3[1] - p1[1]) / 6.0)
        verts += [c1, c2, p2]
        codes += [Path.CURVE4] * 3
    if closed:
        verts.append(points[0])
        codes.append(Path.CLOSEPOLY)
    return Path(verts, codes)


def scan_tile(ax, cx, cy, size, edge=TILE_EDGE, edge_w=0.9, detail=True, z=2):
    """One acquisition: a faint sagittal schematic in a square of side `size`."""
    x0, y0 = cx - size / 2.0, cy - size / 2.0

    def place(points):
        return [(x0 + x * size, y0 + y * size) for x, y in points]

    ax.add_patch(PathPatch(_smooth(place(_OUTLINE_FIT), True), facecolor=TILE_FACE,
                           edgecolor=edge, linewidth=edge_w, zorder=z,
                           joinstyle="round", capstyle="round"))
    if detail:
        for s in _SULCI_FIT:
            ax.add_patch(PathPatch(_smooth(place(s), False), facecolor="none",
                                   edgecolor="#c9c4b7", linewidth=max(0.45, edge_w * 0.6),
                                   alpha=0.85, zorder=z, capstyle="round"))


def label_tag(ax, cx, cy, text, changed, width, height=2.3, size=None):
    """The training label, outside the tile.

    A recorded label is a plain outlined tag. A deliberately changed one is solid amber
    with a notch cut into its leading edge, so it says "changed" by shape as well as by
    colour: no hatching, no texture.
    """
    size = SCALE["label"] if size is None else size
    x0, y0 = cx - width / 2.0, cy - height / 2.0
    box = "round,pad=0,rounding_size=0.34"
    if changed:
        ax.add_patch(plt.Rectangle((x0, y0), width, height, facecolor=AMBER,
                                   edgecolor="none", zorder=4))
        ax.add_patch(plt.Rectangle((x0, y0), width, height, facecolor="none",
                                   edgecolor=AMBER_EDGE, linewidth=1.0, zorder=5))
        # the notch: a bite out of the leading edge, in the page colour
        ax.add_patch(plt.Circle((x0, cy), height * 0.27, facecolor=GROUND,
                                edgecolor="none", zorder=6))
        ax.add_patch(plt.Circle((x0, cy), height * 0.27, facecolor="none",
                                edgecolor=AMBER_EDGE, linewidth=1.0, zorder=6,
                                alpha=0.0))
        ax.text(cx + height * 0.16, cy, text, ha="center", va="center", fontsize=size,
                color=AMBER_INK, zorder=7)
    else:
        ax.add_patch(plt.Rectangle((x0, y0), width, height, facecolor="#ffffff",
                                   edgecolor=TILE_EDGE, linewidth=0.9, zorder=4))
        ax.text(cx, cy, text, ha="center", va="center", fontsize=size, color=INK, zorder=7)


def rule(ax, x0, x1, y, color=RULE, width=1.0):
    ax.plot([x0, x1], [y, y], color=color, linewidth=width, zorder=1,
            solid_capstyle="butt")


def footer(ax, x, y, text, color=MUTED, mono=False, ha="left"):
    ax.text(x, y, text, fontsize=SCALE["mono"] if mono else SCALE["footer"],
            color=color, va="center", ha=ha,
            family="DejaVu Sans Mono" if mono else "DejaVu Sans")


def save(fig, out_dir, stem, facecolor=GROUND):
    os.makedirs(out_dir, exist_ok=True)
    paths = []
    for ext in ("png", "pdf"):
        path = os.path.join(out_dir, f"{stem}.{ext}")
        fig.savefig(path, facecolor=facecolor, dpi=220)
        paths.append(path)
    plt.close(fig)
    return paths
