"""Regenerate the published figure from the budget sweep."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator


def draw(directory):
    with (directory / "budget.csv").open() as f:
        values = {(r["mode"], int(r["budget"])): int(r["transfer_correct"]) for r in csv.DictReader(f)}
    plt.rcParams.update({"font.family": "DejaVu Sans", "svg.fonttype": "none",
                         "svg.hashsalt": "review-desk", "axes.spines.top": False,
                         "axes.spines.right": False, "axes.spines.left": False,
                         "axes.spines.bottom": False, "text.color": "#202428"})
    fig, ax = plt.subplots(figsize=(8.4, 3.9))
    fig.subplots_adjust(left=.27, right=.925, top=.75, bottom=.25)
    fig.text(.065, .90, "When does reusing a check help?", size=17, weight="medium")
    fig.text(.065, .82, "Correct verdicts on the same 36 warehouse reviews", size=11, color="#495058")
    for y, mode in enumerate(("skills", "beliefs", "retrieval")):
        lo, hi = values[mode, 5], values[mode, 6]
        ax.plot([lo, hi], [y, y], color="#9199a0", lw=1.6, zorder=2)
        ax.scatter([hi], [y], s=85, edgecolor="#1f445f", facecolor="white", linewidth=1.6, zorder=3)
        ax.scatter([lo], [y], s=26, color="#1f445f", zorder=4)
        for x in {lo, hi}:
            ax.annotate(str(x), (x,y), xytext=(0,9), textcoords="offset points",
                        ha="center", va="bottom", fontsize=9)
    ax.set(xlim=(-.7, 37.5), ylim=(-.55,2.65), yticks=[2,1,0],
           yticklabels=["Retrieval", "Versioned beliefs", "Beliefs + saved checks"])
    ax.xaxis.set_major_locator(MultipleLocator(6))
    ax.tick_params(length=0, pad=7, labelsize=10, colors="#414950")
    ax.grid(axis="x", color="#e1e4e6", lw=.7)
    ax.set_axisbelow(True)
    fig.text(.065, .075, "Filled dot: five calls     Open circle: six calls     Concentric marks: same score",
             size=9, color="#414950")
    fig.savefig(directory / "transfer.svg", metadata={"Date": None})
    plt.close(fig)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default=Path("results"), type=Path)
    draw(parser.parse_args().out)
