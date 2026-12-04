"""Dessiner la précision et le rappel à partir des mesures JSONL (Matplotlib)."""
import argparse
from collections import defaultdict
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    groups = defaultdict(list)
    for line in args.data.read_text().splitlines():
        row = json.loads(line)
        groups[row["repo"], row["model"]].append(row)

    fig, axes = plt.subplots(1, 2, figsize=(11, max(4, 0.41 * len(groups) + 1.5)), sharey=True)
    for axis, title, other in zip(axes, ("Précision", "Rappel"), ("fp", "fn")):
        for i, rows in enumerate(groups.values()):
            valid = [row for row in rows if row["status"] == "ok"]
            positives = sum(row["tp"] for row in valid)
            total = positives + sum(row[other] for row in valid)
            if total:
                value = 100 * positives / total
                axis.barh(i, value, color="#146e70" if other == "fp" else "#3f548c", height=0.56)
                axis.text(min(value + 2, 101), i, f"{value:.0f} %", va="center", fontsize=9)
                for row in valid:
                    count = row["tp"] + row[other]
                    if count:
                        axis.plot(100 * row["tp"] / count, i, "o", color="#20242c", markersize=3)
            else:
                axis.text(2, i, "indisponible", va="center", fontsize=9)
        axis.set(xlim=(0, 115), xticks=range(0, 101, 25), title=title, xlabel="%")
        axis.grid(axis="x", alpha=0.25)
        axis.set_axisbelow(True)
    axes[0].set_yticks(range(len(groups)), [f"{repo} · {model}" for repo, model in groups])
    axes[0].invert_yaxis()
    fig.suptitle("Contrôles ciblés · précision et rappel par dépôt")
    fig.text(0.5, 0.01, "Barres : scores agrégés. Points : scores par passage.", ha="center", fontsize=9)
    fig.tight_layout(rect=(0, 0.04, 1, 0.95))
    fig.savefig(args.output, dpi=150)


if __name__ == "__main__":
    main()
