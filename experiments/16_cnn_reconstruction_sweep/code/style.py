"""Shared look for the repository's README figures.

Every figure script reads repository files through `paths(root)`; nothing is
typed in by hand except labels.  Keep this module small so a reader can see
the whole visual vocabulary at once.

Print B&W: hue is never the sole channel. Series use linestyle + marker fill.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

INK = "#111111"
MUTED = "#555555"
FAINT = "#cccccc"
GRID = "#e8e8e8"
# Aliases kept for older call sites; all map onto the grayscale contract.
TRAIN = "#111111"      # slice-random / primary series
TEST = "#555555"       # patient-grouped / secondary
ACC = "#111111"        # accuracy
BAL = "#555555"        # balanced accuracy / grouped series
REF = "#111111"        # a published value that the work did not reproduce
OK = "#333333"
PANEL = "#f5f5f5"
HOT_FACE = "#e8e8e8"   # highlight fill (was blue wash)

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
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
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
