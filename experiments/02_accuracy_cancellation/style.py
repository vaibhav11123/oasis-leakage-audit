"""Shared look for the repository's README figures.

Every figure script reads repository files through `paths(root)`; nothing is
typed in by hand except labels.  Keep this module small so a reader can see
the whole visual vocabulary at once.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Print B&W: no hue-only encoding (Wong / Nature print bar).
INK = "#111111"
MUTED = "#555555"
FAINT = "#bbbbbb"
GRID = "#dddddd"
TRAIN = "#111111"      # slice-random / training side
TEST = "#666666"       # patient-grouped / test side
ACC = "#111111"        # accuracy
BAL = "#444444"        # balanced accuracy
REF = "#111111"        # gap / unreproduced published
OK = "#333333"
PANEL = "#ffffff"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 8.5,
    "axes.edgecolor": FAINT,
    "axes.labelcolor": INK,
    "axes.titlecolor": INK,
    "text.color": INK,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.dpi": 110,
    "savefig.dpi": 220,
})


def clean(ax, grid_axis=None):
    for side in ("left", "bottom"):
        ax.spines[side].set_color(FAINT)
    if grid_axis:
        ax.grid(axis=grid_axis, color=GRID, linewidth=0.6, zorder=0)
        ax.set_axisbelow(True)
    ax.tick_params(length=0)


def footer(fig, text, y=0.012):
    fig.text(0.008, y, text, fontsize=6.6, color=MUTED, ha="left", va="bottom")


def save(fig, out_dir, stem):
    import os
    os.makedirs(out_dir, exist_ok=True)
    png = os.path.join(out_dir, stem + ".png")
    svg = os.path.join(out_dir, stem + ".svg")
    fig.savefig(png, bbox_inches="tight", facecolor="white")
    fig.savefig(svg, bbox_inches="tight", facecolor="white")
    return png, svg


SWEEP_TABLE = "experiments/16_cnn_reconstruction_sweep/results/all_combinations.csv"
SWEEP_CITE = "experiments/16_cnn_reconstruction_sweep/checksums.sha256"


def repo_file(root, rel):
    """A path printed in a figure has to exist in the tree it is built against."""
    import os
    if not os.path.exists(os.path.join(root, rel)):
        raise SystemExit("figure cites a path that is not in the tree: " + rel)
    return rel


def sweep_source(root):
    """Where the 51-row table is, said truthfully for the tree being built against."""
    import os
    repo_file(root, SWEEP_CITE)
    if os.path.exists(os.path.join(root, SWEEP_TABLE)):
        return SWEEP_TABLE
    return (SWEEP_TABLE + " (not committed at this commit; its sha256 is in "
            + SWEEP_CITE + ")")
