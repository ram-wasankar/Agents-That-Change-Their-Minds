"""Draw the warehouse review comparison from the measured budget sweep."""
import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

METHODS = ("retrieval", "beliefs", "skills")
LABELS = ("Retrieval", "Versioned beliefs", "Beliefs + saved checks")


def draw(directory):
    with (directory / "budget.csv").open(newline="") as f:
        rows = {(r["mode"], int(r["budget"])): r for r in csv.DictReader(f)}
    total, = {int(r["n"]) for r in rows.values()}

    ink, graphite, silver = "#242424", "#424242", "#C5C5C5"
    with plt.rc_context({"font.family": "DejaVu Sans", "font.size": 11,
                         "svg.fonttype": "none", "svg.hashsalt": "warehouse-review-v2",
                         "text.color": ink, "axes.labelcolor": ink}):
        fig, panels = plt.subplots(1, 2, figsize=(8.5, 3.12))
        fig.subplots_adjust(left=.235, right=.96, top=.70, bottom=.20, wspace=.16)
        for ax, budget in zip(panels, (5, 6)):
            ax.set_title(f"{budget} evidence calls", loc="left", fontsize=12, pad=10)
            ax.set(xlim=(0, total + 4.2), ylim=(-.52, 2.5), yticks=[2, 1, 0],
                   yticklabels=LABELS if budget == 5 else [""] * 3)
            ax.set_xticks([0, total // 3, 2 * total // 3, total])
            ax.tick_params(axis="both", length=0, colors=ink, pad=6)
            ax.tick_params(axis="x", labelsize=9)
            for spine in ax.spines.values():
                spine.set_visible(False)
            ax.grid(axis="x", color="#e4e4e4", linewidth=.55)
            ax.set_axisbelow(True)
            for y, mode in zip((2, 1, 0), METHODS):
                row = rows[mode, budget]
                correct, complete = int(row["transfer_correct"]), int(row["correct_complete"])
                ax.barh(y, complete, height=.37, color=graphite)
                ax.barh(y, correct - complete, left=complete, height=.37, color=silver)
                ax.annotate(str(correct), (correct, y), xytext=(4, 0),
                            textcoords="offset points", va="center", fontsize=10)
                if 0 < complete < correct:
                    ax.text(complete / 2, y, str(complete), ha="center", va="center",
                            fontsize=9, color="white")
        fig.legend(handles=[Patch(color=graphite, label="Complete evidence"),
                            Patch(color=silver, label="Incomplete evidence")],
                   loc="upper left", bbox_to_anchor=(.228, .99), borderaxespad=0,
                   frameon=False, ncol=2, handlelength=1, handleheight=.7,
                   columnspacing=1.8, handletextpad=.5, fontsize=10)
        fig.supxlabel(f"Correct verdicts (out of {total} reviews)", x=.59, y=.018, fontsize=10)
        fig.savefig(directory / "transfer.svg", metadata={"Date": None})
        plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default=Path("results"), type=Path)
    draw(parser.parse_args().out)
