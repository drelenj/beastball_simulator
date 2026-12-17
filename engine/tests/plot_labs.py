"""Run offline with matplotlib 3.10.8. No engine imports."""

from pathlib import Path
import csv
import matplotlib.pyplot as plt

out = Path("audit/native/cx/labs")


def data(name):
    with (out / (name + ".csv")).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


blue = "#205796"
teal = "#007968"
red = "#b6441d"
ink = "#182d43"
plt.rcParams.update(
    {
        "text.color": ink,
        "xtick.color": ink,
        "ytick.color": ink,
        "axes.labelcolor": ink,
        "font.size": 11,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "axes.edgecolor": "#98abba",
        "axes.axisbelow": True,
    }
)
fig, axes = plt.subplots(4, 2, figsize=(14, 16))
fig.subplots_adjust(
    left=0.08, right=0.97, bottom=0.075, top=0.9, hspace=0.68, wspace=0.25
)
fig.text(0.06, 0.955, "Beastball   /   Movement and timing", weight="bold", fontsize=25)
fig.text(
    0.06,
    0.925,
    "CX-2    •    17 Dec 2026 scale    /    1 ms integration    /    712 measured bodies",
    fontsize=13,
    color=teal,
)


def panel(i, title, xlabel, ylabel):
    ax = axes.flat[i - 1]
    ax.set_title(f"L{i}    {title}", loc="left", weight="bold", pad=10)
    ax.set(xlabel=xlabel, ylabel=ylabel)
    ax.grid(axis="y", color="#dfe6ec")
    ax.tick_params(length=0, pad=6)
    return ax


def line(ax, rows, x, y, label, color=teal):
    ax.plot(
        [float(a[x]) for a in rows],
        [float(a[y]) for a in rows],
        label=label,
        lw=2.3,
        color=color,
        marker="o" if len(rows) < 12 else None,
        ms=5,
    )
    ax.legend(frameon=False, ncols=2, fontsize=9, loc="best")


a = panel(1, "Sprint from rest", "Time (ms)", "Speed (m/s)")
for s, c in zip(["0.4", "0.7", "1.0"], [red, blue, teal]):
    line(
        a,
        [
            r
            for r in data("paths")
            if r["speed"] == r["acceleration"] == s and int(r["ms"]) <= 2500
        ],
        "ms",
        "v",
        f"Both {s}",
        c,
    )
a = panel(2, "Full stop", "Deceleration", "Stopping distance (m)")
for frac, label, c in [("1", "22.35 m/s", blue), ("0.5", "Half speed", teal)]:
    line(a, [r for r in data("brake") if r["fraction"] == frac], "decel", "m", label, c)
a = panel(3, "90° cut at 22.35 m/s", "Agility", "Time (s)")
a.axhline(1.2, color=ink, ls=":", label="1.2 s")
for h, c in [("anticipate", red), ("tangent", teal)]:
    line(
        a,
        [
            r
            for r in data("turn")
            if r["hips"] == h and r["fraction"] == "1" and r["degrees"] == "90"
        ],
        "agility",
        "cut_s",
        h.title(),
        c,
    )
a = panel(
    4, "One cut, six paths per gap", "Initial centre separation (m)", "Escape (%)"
)
a.bar(range(1, 31), [100 * float(r["escape"]) for r in data("chase")], color=blue)
a.scatter(1, 0, color=red, zorder=4, clip_on=False)
a.set_xticks([1, 5, 10, 15, 20, 25, 30])
a = panel(5, "Half turn", "Agility", "Elapsed (ms)")
line(a, data("facing"), "rating", "hip_ms", "Torso", blue)
line(a, data("facing"), "rating", "head_ms", "Gaze")
a = panel(6, "Response clocks", "Reaction or Reflex", "Time (ms)")
for field, label, c in [
    ("cadence_ms", "Cadence", blue),
    ("reaction_ms", "Reaction", teal),
    ("reflex_lead_ms", "Last revision lead", red),
]:
    line(a, data("timing"), "rating", field, label, c)
a = panel(
    7, "Standing reach reconstruction", "Measured height (m)", "Derived − measured (mm)"
)
a.scatter(
    [float(r["H"]) for r in data("body")],
    [1000 * (float(r["derived"]) - float(r["measured"])) for r in data("body")],
    s=9,
    color=blue,
    alpha=0.45,
)
a.axhline(0, lw=1, color=ink)
a = panel(8, "Vertical rise", "Jumping", "Apex above takeoff (m)")
line(a, data("leap")[::2], "jump", "apex", "CX standing and running")
line(a, data("leap")[::2], "jump", "Py_jump", "Python map", blue)
fig.text(
    0.06,
    0.018,
    "L4 uses one median arm reach as the touch radius. At 1 m the runner begins inside it. L7 uses an in-sample fit.",
    fontsize=10,
)
fig.savefig(out / "movement.png", dpi=150)
