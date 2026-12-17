"""Render T6 directly from the per-placement data. No interpolation."""

import csv
import math
from pathlib import Path
from statistics import mean

import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

OUT = Path("audit/native/cx/air")
with (OUT / "saves.csv").open() as f:
    rows = [r for r in csv.DictReader(f) if float(r["goalkeeping"]) == 0.7]
with (OUT / "map.csv").open() as f:
    by_dist = [
        r for r in csv.DictReader(f) if r["distance"] != "all" and r["share"] == "all"
    ]

ink = "#122a3c"
fig = plt.figure(figsize=(13.2, 7.5), facecolor="#fafbf8")
fig.text(
    0.065,
    0.928,
    "T6    |    Keeper saves on placed overhand shots",
    fontsize=21,
    color=ink,
    weight="bold",
)
fig.text(
    0.065,
    0.877,
    "Ideal lateral placement, two hands, standing at the goal plane. A save includes a live deflection that stays out.",
    fontsize=12,
    color=ink,
)
cmap = LinearSegmentedColormap.from_list("sea", ["#eef2ed", "#72c8b7", "#014759"])
grid = fig.add_gridspec(
    2,
    3,
    left=0.068,
    right=0.956,
    bottom=0.19,
    top=0.787,
    hspace=0.55,
    wspace=0.26,
    height_ratios=[1.2, 1],
)
ax = fig.add_subplot(grid[0, :])
ax.set_facecolor("none")
x = [float(r["distance"]) for r in by_dist]
ax.axhspan(20, 40, color="#f4e5be", alpha=0.85)
for key, label, color in [
    ("saved", "All saves", "#015366"),
    ("secure", "Secured", "#93602b"),
]:
    y = [float(r[key]) * 100 for r in by_dist]
    ax.plot(x, y, color=color, linewidth=2.6, marker="o", label=label)
ax.set_ylim(0, 104)
ax.set_xlim(4, 46)
ax.set_xticks(x, [f"{int(v)} m" for v in x])
ax.set_yticks([0, 20, 40, 60, 80, 100], [f"{v}%" for v in [0, 20, 40, 60, 80, 100]])
ax.set_title(
    "Equal weight per reachable aim, speed and Catching rating",
    loc="left",
    color=ink,
    fontsize=12,
    pad=12,
)
ax.text(
    44, 30, "20–40% reference", color="#705528", weight="bold", ha="right", va="center"
)
ax.legend(loc="upper right", ncol=2, frameon=False)
ax.grid(axis="y", color=ink, alpha=0.08)
ax.spines[:].set_visible(False)
ax.tick_params(length=0, pad=7, colors=ink)
for i, d in enumerate([5, 10, 25]):
    ax = fig.add_subplot(grid[1, i])
    ax.set_aspect("equal")
    ax.set_axis_off()
    ax.plot(
        [v / 100 for v in range(-300, 301)],
        [math.sqrt(max(0, 9 - (v / 100) ** 2)) for v in range(-300, 301)],
        color=ink,
        lw=1.2,
    )
    ax.plot([-3, 3], [0, 0], color=ink, lw=1.2)
    positions = {}
    for r in rows:
        if int(r["distance"]) == d:
            pos = (float(r["lateral"]), float(r["height"]))
            pool = positions.setdefault(pos, [])
            if int(r["reachable"]):
                pool.append(1 - float(r["p_goal"]))
    for (y, z), pool in positions.items():
        if not pool:
            ax.scatter(y, z, marker="x", s=45, c="#909aa1", linewidth=1.5)
        else:
            val = mean(pool)
            ax.scatter(y, z, s=230, c=[cmap(val)], edgecolors="#bed4cd", linewidth=0.5)
            ax.text(
                y,
                z,
                str(round(100 * val)),
                ha="center",
                va="center",
                fontsize=7.4,
                color="white" if val > 0.7 else ink,
            )
    ax.set_title(
        f"{d} m   ·   {sum(bool(v) for v in positions.values())}/28 aims reachable",
        color=ink,
        weight="bold",
        fontsize=11,
        pad=9,
    )
fig.text(
    0.065,
    0.106,
    "Numbers show save percentage at each point. A cross means no legal direct overhand solution at any tested speed.",
    color=ink,
    fontsize=11,
)
fig.text(
    0.065,
    0.064,
    "All five speed shares and seven Catching ratings are pooled. Goalkeeping has no motor effect with the action supplied.",
    color=ink,
    fontsize=11,
)
fig.savefig(OUT / "keeper.png", dpi=155)
