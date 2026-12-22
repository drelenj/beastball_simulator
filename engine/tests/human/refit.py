"""Run after building cx_fit, cx_tackle and cx_decide. No match outcomes used."""

from pathlib import Path
import io, subprocess, csv, sys, tempfile, collections
import openpyxl, numpy as np

B = Path(sys.argv[1]).absolute()
D = Path("audit/native/cx/human")
R = Path("engine/rules")
P = R / "physical-v2.txt"
book = openpyxl.load_workbook(
    "audit/rosters/human-men-0.1.xlsx", read_only=True, data_only=True
)
rows = iter(book["Players"].values)
headers = next(rows)
rows = [dict(zip(headers, row)) for row in rows if row[0]]
assert len(rows) == 647 and len({r["Team"] for r in rows}) == 26
X = np.asarray(
    [
        [r[k] for k in headers[5:9]]
        + [
            r[k + " (rating)"] / 100
            for k in (
                "Speed",
                "Acceleration",
                "Deceleration",
                "Agility",
                "Jumping",
                "Catching",
                "Throw Power",
                "Strength",
                "Balance",
                "Ball Handling",
                "Tackling",
            )
        ]
        for r in rows
    ]
)


def execute(name, *args, stdin=""):
    return subprocess.run(
        [B / name, R / "section13.txt", *args],
        input=stdin,
        capture_output=False,
        stdout=subprocess.PIPE,
        text=True,
        check=True,
    ).stdout


data = io.StringIO()
np.savetxt(data, X)
fit = np.loadtxt(io.StringIO(execute("cx_fit", stdin=data.getvalue())))


def write(name, header, rows):
    with (D / (name + ".csv")).open("w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header.split())
        w.writerows(rows)


field = X[[r["Position"] != "KPR" for r in rows]]
h, m, s, r = field[:, :4].T
proj = np.linalg.lstsq(np.c_[np.ones_like(h), h, s], np.c_[r, m], rcond=None)[0]
grid = []
for height in np.percentile(h, [5, 50, 95]):
    for ratio in np.percentile(s / h, [5, 50, 95]):
        span = height * ratio
        grid.append([len(grid), height, ratio, span, *([1, height, span] @ proj)])
write("grid", "id height ratio span reach mass", grid)
write(
    "catch_expectation",
    "relative_mps league_mean_p_set_two_hands",
    enumerate(fit[:, 12:].mean(axis=0)),
)
build = X[:, [0, 3, 1]]


def setrow(first, values, source="RW8, men 0.1"):
    keys = " ".join(first.split())
    line = keys + " = " + " ".join(f"{x:.15g}" for x in values) + " # " + source
    lines = P.read_text().splitlines()
    for j, l in enumerate(lines):
        if l.startswith(keys + " ="):
            lines[j] = line
            break
    else:
        lines.append(line)
    P.write_text("\n".join(lines) + "\n")


setrow("mass05 mass25 mass50 mass75 mass95", np.percentile(m, [5, 25, 50, 75, 95]))
setrow("avg_height avg_reach avg_mass", build.mean(axis=0))
for name, v in zip(
    "top drive brake lateral leap catch_slope throw_max grip".split(), fit.T
):
    b = np.linalg.lstsq(build - build.mean(axis=0), v - v.mean(), rcond=None)[0]
    setrow(
        " ".join(p + name for p in ["mean_", "sd_", "coef_h_", "coef_r_", "coef_m_"]),
        [v.mean(), v.std(), *b],
    )
# Normalised physical challenges. Midpoint and resolution of the bracket
# straddling the transition. Odd athletes reserved for validation.
checks = []
for i, (name, cap, challenge) in enumerate(
    [
        ("fall", fit[:, 8], np.arange(1, 5, 0.1)),
        ("escape", fit[:, 9], fit[:, 11]),
        ("strip", fit[:, 10], np.arange(100, 2100, 100)),
    ]
):
    z = (challenge[:, None] / cap).T
    a = np.sort(z[::2].ravel())
    k = np.searchsorted(a, 1, side="right")
    mid = (a[k - 1] + a[k]) / 2
    sd = (a[k] - a[k - 1]) / 2
    p = 1 / (1 + np.exp(np.clip((mid - z[1::2]) / sd, -700, 700)))
    checks.append([name, len(a), p.size, np.mean((p - (z[1::2] > 1)) ** 2)])
    setrow("d_" + name + " d_" + name + "_width", [mid, sd])
with tempfile.TemporaryDirectory() as t:
    path = Path(t) / "tackle.csv"
    execute("cx_tackle", path)
    groups = collections.defaultdict(list)
    for x in csv.DictReader(path.open()):
        key = (
            float(x["speed"]),
            abs(int(x["angle"])),
            float(x["strength"]),
            ["drive", "contain_drive", "wrap"].index(x["technique"]),
        )
        groups[key].append(
            (float(x["holder_kg"]), float(x["carrier_kg"]), int(x["tackle"]))
        )
    errors = []
    with (R / "tackle-v1.txt").open("w") as out:
        for k, g in sorted(groups.items()):
            train = sorted(set((a, b) for a, b, y in g), key=lambda x: (sum(x), x))[::2]
            prob = np.mean([y for a, b, y in g if (a, b) in train])
            errors.extend((y - prob) ** 2 for a, b, y in g if (a, b) not in train)
            print(*k, prob, file=out)
    checks.append(["tackle", len(errors), len(errors), np.mean(errors)])
    write("responses", "family train test brier", checks)
    import os

    os.environ["CX_FAST_ONLY"] = "1"
    execute("cx_decide", R / "epv-v1.txt", D, "solve")
    gain = float(list(csv.DictReader((D / "fixation.csv").open()))[3]["k_fix"])
    setrow("fix_deg k_fix", [5, gain], "RW8 fixation lab")
