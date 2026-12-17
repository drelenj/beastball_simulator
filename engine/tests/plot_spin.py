"""CX-3C T9 and T10. Show recorded cells only, with no fitted curves."""

import csv
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

OUT = Path("audit/native/cx/air")
ink, teal, orange, slate = "#14324b", "#007466", "#b7450e", "#48608c"
paper = "#fafbf8"


def rows(name):
    with (OUT / f"{name}.csv").open(encoding="utf8") as f:
        return list(csv.DictReader(f))


def panel(ax, title, xlabel):
    ax.set_facecolor(paper)
    ax.set_title(title, loc="left", fontsize=12, weight="bold", color=ink, pad=10)
    ax.grid(axis="y", color="#d6e1df", linewidth=0.7)
    ax.set_axisbelow(True)
    ax.set_xlabel(xlabel, color=ink)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color("#cad6d6")
    ax.tick_params(color="#cad6d6", labelcolor=ink)


def legend(y, entries):
    fig.legend(
        [Line2D([0], [0], color=c, marker=m) for _, c, m in entries],
        [label for label, _, _ in entries],
        loc="upper left",
        bbox_to_anchor=(0.049, y),
        frameon=False,
        ncol=len(entries),
        labelcolor=ink,
        handlelength=1.6,
    )


fig, axes = plt.subplots(2, 2, figsize=(12.8, 9.6), facecolor=paper)
fig.subplots_adjust(
    top=0.826, bottom=0.108, left=0.076, right=0.966, wspace=0.19, hspace=0.75
)
fig.text(
    0.055,
    0.944,
    "Throw direction and bounce response",
    color=ink,
    weight="bold",
    fontsize=21,
)
fig.text(
    0.055,
    0.901,
    "T9    Full command  ·  Throw Power 1.0  ·  Throw Accuracy 0.7  ·  Lower angular error means more precision.",
    fontsize=11,
    color=ink,
)
styles = [("Toward", teal, "o"), ("Away", orange, "^"), ("Across", slate, "s")]
legend(0.898, styles)
for ax, mode, label in zip(axes[0], ["run", "plant"], ["On the run", "Planted"]):
    panel(ax, label + "   /   Angular σ (degrees)", "Approach speed (m/s)")
    cells = [
        d for d in rows("motor_order") if d["mode"] == mode and float(d["u"]) != 22.35
    ]
    for (_, color, marker), key in zip(
        styles, ["TP1_TA70_toward_deg", "away_deg", "across_deg"]
    ):
        ax.plot(
            [float(d["u"]) for d in cells],
            [float(d[key]) for d in cells],
            color=color,
            marker=marker,
            lw=2,
        )
    ax.set_xticks(
        [0, 5.588, 11.176, 13.41, 16.764, 22.352],
        ["0", "5.59", "11.18", "13.41", "16.76", "22.35"],
    )
fig.text(
    0.055,
    0.485,
    "T10    Full command  ·  Controlled impact at the release speed after spin cost  ·  Incidence measured from horizontal.",
    fontsize=11,
    color=ink,
)
styles = [
    ("No spin", ink, "o"),
    ("Side", orange, "^"),
    ("Back", slate, "s"),
    ("Top", teal, "D"),
]
legend(0.477, styles)
cells = [r for r in rows("spin") if float(r["effort"]) == 1]
ax, bx = axes[1]
panel(ax, "Post-bounce speed (m/s)   /   0 or 190 rad/s", "Incidence (degrees)")
panel(bx, "Lateral kick (degrees)   /   Sidespin", "Commanded spin (rad/s)")
for (label, color, marker), name in zip(styles, ["none", "side", "back", "top"]):
    data = [r for r in cells if r["spin"] == name and float(r["rate"]) in (0, 190)]
    ax.plot(
        [float(r["incidence"]) for r in data],
        [float(r["out_speed"]) for r in data],
        color=color,
        marker=marker,
        ms=5,
    )
for angle, dash in [(10, ":"), (30, "-"), (60, "--")]:
    data = [
        r
        for r in cells
        if r["spin"] in ("none", "side") and float(r["incidence"]) == angle
    ]
    bx.plot(
        [float(r["rate"]) for r in data],
        [float(r["kick_deg"]) for r in data],
        color=orange,
        ls=dash,
        lw=2,
        marker="^",
        ms=5,
    )
    bx.text(196, float(data[-1]["kick_deg"]), f"{angle}°", va="center", color=ink)
bx.set_xlim(-6, 221)
bx.set_xticks([0, 47.5, 95, 142.5, 190])
fig.text(
    0.055,
    0.024,
    "The 22.35 and 22.352 m/s rows overlap. Only the latter is plotted. A negative kick points toward −y for travel along +x.",
    fontsize=10,
    color=ink,
)
fig.savefig(OUT / "moving-spin.png", dpi=150)
