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
from matplotlib.patches import FancyBboxPatch, PathPatch

# ---------------------------------------------------------------- palette (print B&W)
# Grayscale only: hue is never the sole channel. "Changed" marks use fill + notch/shape
# (see label_tag), not amber. Wong / Nature print bar.
INK = "#111111"
MUTED = "#555555"
RULE = "#cccccc"
GROUND = "#ffffff"
TILE_FACE = "#ececec"
TILE_EDGE = "#888888"
FRAME = "#bbbbbb"
NAVY = "#111111"           # primary structure (was navy)
AMBER = "#666666"          # deliberately changed — gray fill; pair with shape
AMBER_EDGE = "#222222"
AMBER_INK = "#111111"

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
    "savefig.dpi": 300,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "hatch.linewidth": 0.6,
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
# The tile's shape: a real illustration's silhouette, not a drawing of my own.
# assets/brain_tile.json holds one closed polygon traced from a CC0 brain icon, with its
# source URL, author and licence in the same file. The same path is drawn at every size.
_ASSET = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "brain_tile.json")


def _load_tile():
    import json
    with open(_ASSET) as fh:
        data = json.load(fh)
    pts = [(float(x), float(y)) for x, y in data["points"]]
    return pts, data


TILE_POINTS, TILE_SOURCE = _load_tile()
MAX_TILE = 7.6   # above this the silhouette stops reading as a brain


def _polygon_path(points, closed=True):
    codes = [Path.MOVETO] + [Path.LINETO] * (len(points) - 1)
    if closed:
        codes = codes + [Path.CLOSEPOLY]
        points = list(points) + [points[0]]
    return Path(points, codes)


def scan_tile(ax, cx, cy, size, edge=TILE_EDGE, edge_w=0.9, detail=True, z=2,
              face=TILE_FACE, alpha=1.0, frame=True, glyph=0.80):
    """One acquisition: a faint brain silhouette in a square of side `size`.

    The silhouette is the CC0 illustration named in `TILE_SOURCE`; nothing here is drawn
    by hand, and no slice data is implied. It is drawn as an underlay: small inside its
    frame and light, so the navy evaluation outline stays the strongest mark.
    """
    if size > MAX_TILE:
        raise ValueError(
            f"the tile is drawn at {size} canvas units; the traced silhouette stops reading as a "
            f"brain above {MAX_TILE}, so a bigger tile needs a different device, not this path "
            f"scaled up (see assets/brain_tile.json, field `limit`)")
    x0, y0 = cx - size / 2.0, cy - size / 2.0
    if frame:
        ax.add_patch(FancyBboxPatch((x0, y0), size, size,
                                    boxstyle="round,pad=0,rounding_size=%.2f" % (size * 0.12),
                                    facecolor="none", edgecolor=FRAME, linewidth=0.7, zorder=z))
    g = size * glyph
    gx, gy = cx - g / 2.0, cy - g / 2.0
    pts = [(gx + x * g, gy + y * g) for x, y in TILE_POINTS]
    ax.add_patch(PathPatch(_polygon_path(pts), facecolor=face, edgecolor=edge,
                           linewidth=edge_w, alpha=alpha, zorder=z + 0.1,
                           joinstyle="round", capstyle="round"))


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
