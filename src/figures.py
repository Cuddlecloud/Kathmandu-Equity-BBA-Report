"""Plot sensitivity estimates and restricted case diagnostics."""

import matplotlib as mpl

mpl.use("Agg")
import os
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

os.umask(0o077)
root = Path(__file__).resolve().parents[1]
path = root / "results"
mpl.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 9,
        "axes.spines.right": False,
        "axes.spines.top": False,
        "axes.edgecolor": "#99a8b1",
        "axes.labelcolor": "#26394a",
        "xtick.color": "#26394a",
        "ytick.color": "#26394a",
        "pdf.fonttype": 42,
    }
)


def save(fig, name):
    fig.savefig(path / (name + ".png"), dpi=360, facecolor="white")
    fig.savefig(
        path / (name + ".pdf"), facecolor="white", metadata={"CreationDate": None}
    )
    plt.close(fig)


teal = "#125662"
dark = "#304863"
contrast = "#A94720"
t = pd.read_csv(path / "sensitivity.csv")
t = t[t.term == "se"].set_index("specification")
names = {
    "main": "Full model",
    "remove_search_and_comparison": "Omit search and comparison",
    "confidence_and_composure": "Confidence and composure only",
    "adjust_participation": "Adjust for participation channel",
    "resolve_amount": "Omit conflicting amounts",
    "remove_uniform": "Omit uniform responses",
    "available_items": "Allow one missing item per scale",
    "remove_highest_cook": "Omit most influential response",
}
fig, ax = plt.subplots(figsize=(6.23, 2.85))
fig.subplots_adjust(left=0.375, right=0.987, bottom=0.192, top=0.97)
ax.spines[["left", "bottom"]].set_visible(False)
ax.axvline(0, color="#5b6a72", ls=(0, (3, 2)), lw=0.9)
for j, (key, lab) in enumerate(names.items()):
    row = t.loc[key]
    c = teal if not j else (contrast if j == len(names) - 1 else dark)
    ax.plot([row.lower, row.upper], [j, j], lw=1.55, color=c, solid_capstyle="round")
    ax.scatter(
        row.b,
        j,
        s=26 if j == 0 else 20,
        marker="D" if j == 0 else "o",
        color=c,
        edgecolors="white",
        linewidth=0.5,
        zorder=3,
    )
ax.set_yticks(np.arange(len(names)), list(names.values()), fontsize=8.6)
ax.get_yticklabels()[0].set_fontweight("bold")
ax.set_ylim(len(names) - 0.5, -0.5)
ax.set_xlim(-0.23, 0.85)
ax.set_xticks([-0.2, 0, 0.2, 0.4, 0.6, 0.8])
ax.tick_params(length=0, pad=3)
ax.grid(axis="x", color="#dfe6e8", lw=0.55)
ax.set_axisbelow(True)
ax.set_xlabel(
    "Self-efficacy coefficient and 95% HC3 interval", labelpad=4, fontsize=8.7
)
save(fig, "sensitivity_figure")
x = pd.read_csv(root / "data/processed/private/items_data.csv").dropna()
d = pd.read_csv(path / "private/influence.csv").set_index("cid").loc[x.cid]
X = np.column_stack(
    [
        np.ones(len(x)),
        x.expgrp == 2,
        x.expgrp == 3,
        x.filter(regex="^fl[1-4]").mean(axis=1),
    ]
)


def resid(y):
    return y - X @ np.linalg.lstsq(X, y, rcond=None)[0]


a = resid(x.filter(regex="^se[1-5]").mean(axis=1).values)
b = resid(x.filter(regex="^dp[1-5]").mean(axis=1).values)
fig, axs = plt.subplots(1, 2, figsize=(6.23, 2.91))
fig.subplots_adjust(left=0.095, right=0.975, bottom=0.19, top=0.86, wspace=0.40)
for ax, hor, vert, su, cap, yl in zip(
    axs,
    [a, d.fitted],
    [b, d.residual],
    ["A   Adjusted association", "B   Residual dispersion"],
    ["Residual self-efficacy", "Fitted decision score"],
    ["Residual decision score", "Residual decision score"],
):
    ax.axhline(0, color="#798994", lw=0.8, ls="--")
    if ax == axs[0]:
        xx = np.arange(a.min(), a.max() + 0.01, 0.01)
        ax.plot(xx, xx * np.dot(a, b) / np.dot(a, a), c=dark, lw=1.1)
    for flag, colour in [(False, teal), (True, contrast)]:
        mask = (d.cook.values > 4 / len(d)) == flag
        ax.scatter(
            np.array(hor)[mask],
            np.array(vert)[mask],
            facecolor=colour,
            alpha=0.84,
            s=20,
            lw=0.5,
            edgecolor="white",
            zorder=3,
            marker="D" if flag else "o",
        )
    ax.set_title(su, loc="left", weight="bold", fontsize=9.3, color=dark, pad=7)
    ax.tick_params(length=2, labelsize=8.5)
    ax.set_xlabel(cap, fontsize=8.7)
    ax.set_ylabel(yl, fontsize=8.7)
save(fig, "private/diagnostics")
