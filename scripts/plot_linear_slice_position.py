"""Render both panels of the linear-arm figure from the aggregate position table."""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--table", type=Path, default=Path("results/slice_position.csv"))
    parser.add_argument("--output-prefix", type=Path,
                        default=Path("docs/figures/fig_linear_slice_position"))
    args = parser.parse_args()
    table = pd.read_csv(args.table)
    x = table["position"].to_numpy()
    fig, (top, bottom) = plt.subplots(2, 1, figsize=(8.2, 6.2), sharex=True,
                                     layout="constrained")
    top.set_title("Linear arm: accuracy and paired gap by slice position", loc="left")
    top.plot(x, table["accuracy_slice_random"], color="#b83c2d", label="Slice-random")
    top.plot(x, table["accuracy_patient_grouped"], color="#273e52", label="Patient-grouped")
    top.set_ylabel("Slice accuracy")
    top.legend(frameon=False, ncol=2)
    bottom.fill_between(x, table["ci_low"], table["ci_high"], color="#aab5bb", alpha=.55,
                        label="95% paired subject bootstrap")
    bottom.plot(x, table["paired_difference"], color="#263238", label="Paired difference")
    bottom.axhline(0, color="#747474", lw=.7)
    bottom.set(xlabel="Export slice index", ylabel="Subject accuracy gap\n(random minus grouped)")
    bottom.legend(frameon=False)
    args.output_prefix.parent.mkdir(parents=True, exist_ok=True)
    for suffix in (".png", ".pdf"):
        fig.savefig(args.output_prefix.with_suffix(suffix), dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    main()
