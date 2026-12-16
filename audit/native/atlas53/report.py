"""Generate match and lab tables with no network access or refitting."""

from collections import Counter, defaultdict
from math import sqrt
from statistics import median, quantiles
import csv
from . import matches
from .matches import csv_table, load, ROOT
from .lab import GRID

ARMS = ("gaze", "pitch", "gaze_back", "pitch_back")
CODES = ("no_belief", "no_crossing", "late_intent", "reach")
REASONS = (
    "body",
    "secure",
    "parry",
    "launch_miss",
    "save_no_touch",
    "no_save",
    "limit",
    "ZR-1",
    "boundary",
    "frame",
    "stopped",
)


def ratio(n, d):
    return f"{100 * n / d:.2f}" if d else "—"


def trial_report():
    rows = []
    goals = []
    bins = defaultdict(Counter)
    totals = defaultdict(Counter)
    with (ROOT.parent / "atlas52/lab_cells.csv").open() as f:
        original = {
            (int(r["cell"]), r["arm"]): int(r["target"]) for r in csv.DictReader(f)
        }
    for lane in range(80):
        data = load(ROOT / "lab" / f"{lane}.gz")
        assert set(map(int, data)) == set(range(lane, len(GRID), 80))
        for idx, arms in data.items():
            j = int(idx)
            power, accuracy, d, angle, speed, level, start = GRID[j]
            assert set(arms) == set(ARMS)
            for arm, r in arms.items():
                c = Counter(r["counts"])
                assert sum(c[k] for k in REASONS) == 200
                assert c["goal"] == sum(
                    c[k]
                    for k in (
                        "no_save",
                        "save_no_touch",
                        "launch_miss",
                        "redirected_in",
                    )
                )
                assert 0 <= c["save"] <= c["target"] <= 200
                assert (
                    c["target"]
                    == original[j, "pitch" if arm.startswith("pitch") else "baseline"]
                )
                raw = r["untouched"]
                assert len(raw) == (c["goal"] - c["redirected_in"] if d >= 60 else 0)
                assert len(set(x[0] for x in raw)) == len(raw)
                by = Counter()
                for i, code, at, margin, first, delivered in raw:
                    assert code in CODES
                    by[code] += 1
                    moving = [
                        vz - tz for use, _, _, _, vx, vy, vz, _, _, tz in delivered
                        if use <= at and (vx or vy or vz)
                    ]
                    goals.append(
                        dict(
                            arm=arm,
                            cell=j,
                            trial=i,
                            seed=52000000 + 1000 * j + i,
                            metres=d,
                            start=start,
                            level=level,
                            reason=code,
                            closest_ms=round(at, 4),
                            margin_m=round(margin, 4),
                            first_save_ms=first,
                            courses=len(delivered),
                            last_vz_error=round(moving[-1], 5) if moving else None,
                            median_vz_error=round(median(moving), 5) if moving else None,
                        )
                    )
                    for use, cap, n, dt, vx, vy, vz, tx, ty, tz in delivered:
                        phase = "before" if use <= at else "after"
                        flight = "lob" if level == "lob" else "placed"
                        interval = (
                            "first"
                            if dt is None
                            else (
                                "1–100"
                                if dt <= 100
                                else "101–200"
                                if dt <= 200
                                else "201–400"
                                if dt <= 400
                                else ">400"
                            )
                        )
                        group = (
                            "1"
                            if n == 1
                            else "2"
                            if n == 2
                            else "3–5"
                            if n <= 5
                            else "6+"
                        )
                        for t in (
                            bins[arm, flight, phase, n, dt],
                            totals[flight, phase, group, interval],
                        ):
                            t["n"] += 1
                            t["vz"] += vz
                            t["true_vz"] += tz
                            for axis, err in zip("xyz", (vx - tx, vy - ty, vz - tz)):
                                t[axis] += err
                                t[axis + "abs"] += abs(err)
                rows.append(
                    dict(
                        cell=j,
                        arm=arm,
                        power=power,
                        accuracy=accuracy,
                        metres=d,
                        angle=angle,
                        speed_share=speed,
                        elevation=level,
                        start=start,
                        n=200,
                        **{
                            k: c[k]
                            for k in (
                                "target",
                                "goal",
                                "save",
                                "redirected_in",
                                *REASONS,
                            )
                        },
                        **{k: by[k] if d >= 60 else None for k in CODES},
                    )
                )
    rows.sort(key=lambda r: (r["cell"], r["arm"]))
    csv_table("lab_cells.csv", rows)
    csv_table(
        "untouched.csv", sorted(goals, key=lambda r: (r["cell"], r["arm"], r["trial"]))
    )
    csv_table(
        "velocity.csv",
        [
            dict(
                arm=arm,
                trajectory=level,
                delivery=phase,
                sighting=n,
                interval_ms=dt,
                count=t["n"],
                **{k: round(v / t["n"], 6) for k, v in t.items() if k != "n"},
            )
            for (arm, level, phase, n, dt), t in sorted(bins.items())
        ],
    )
    text = [
        "# Matched shot trials",
        "",
        "Percentages conditional on the grid. Save % uses unopposed on-target shots. Goal SE is in percentage points. The four reason columns count direct goals from 60 m onwards. See [definitions](README.md).",
        "",
    ]
    for title, pred in [
        ("All trajectories", lambda x: True),
        ("Placed", lambda x: x["elevation"] != "lob"),
        (
            "Placed, positioning target",
            lambda x: x["elevation"] != "lob" and x["start"] == "position",
        ),
        (
            "Placed, goal line",
            lambda x: x["elevation"] != "lob" and x["start"] == "line",
        ),
        ("Upper branch", lambda x: x["elevation"] == "lob"),
    ]:
        text += [
            "## " + title,
            "",
            "|m|Arm|n|Target %|Save %|Goals|Goal % ± SE|Redirected in|No belief|No crossing|Late|Reach|30 s limit|Zone whistle|",
            "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
        for dist in [*range(10, 101, 10), "60+"]:
            for arm in ARMS:
                sub = [
                    r
                    for r in rows
                    if r["arm"] == arm
                    and pred(r)
                    and (r["metres"] == dist or (dist == "60+" and r["metres"] >= 60))
                ]

                def val(key):
                    return sum(r[key] for r in sub)

                n = val("n")
                se = (
                    100
                    * sqrt(sum(r["goal"] * (200 - r["goal"]) / 199 for r in sub))
                    / n
                )
                text.append(
                    "|"
                    + "|".join(
                        map(
                            str,
                            [
                                dist,
                                arm,
                                n,
                                ratio(val("target"), n),
                                ratio(val("save"), val("target")),
                                val("goal"),
                                ratio(val("goal"), n) + f" ± {se:.2f}",
                                val("redirected_in"),
                                *(
                                    val(k) if sub[0]["metres"] >= 60 else "—"
                                    for k in CODES
                                ),
                                val("limit"),
                                val("ZR-1"),
                            ],
                        )
                    )
                    + "|"
                )
        text.append("")
    text += [
        "## Delivered velocities at untouched long goals",
        "",
        "Both headings and both execution models pooled. Error is delivered minus true velocity at capture, m/s. Time category refers to use before or after closest passage. The count includes visible initialization frames. Each distinct used course enters once. Full split by arm, count and interval in [velocity.csv](velocity.csv).",
        "",
        "|Flight|Used|Sightings|Interval ms|N|Believed vz|True vz|Bias x|Bias y|Bias z|MAE z|",
        "|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for key, c in sorted(totals.items()):
        text.append(
            "|"
            + "|".join(
                (
                    *key,
                    str(c["n"]),
                    *(
                        f"{c[k] / c['n']:.3f}"
                        for k in ("vz", "true_vz", "x", "y", "z", "zabs")
                    ),
                )
            )
            + "|"
        )
    text += [
        "",
        "## Goal-level distributions, 60 m and beyond",
        "",
        "Each untouched goal contributes once. P10 / P50 / P90 use linear interpolation between observations. Vertical errors use moving estimates delivered by closest passage. Goals without those estimates contribute only to the reach margin.",
        "",
        "|Trajectory|Arm|Goals|With velocity|Last vz error (m/s)|Within-goal median vz error (m/s)|Closest reach margin (m)|",
        "|---|---|---:|---:|---|---|---|",
    ]
    for high in (False, True):
        for arm in ARMS:
            sub = [
                g for g in goals if g["arm"] == arm and (g["level"] == "lob") == high
            ]
            def distribution(key):
                xs = [g[key] for g in sub if g[key] is not None]
                q = quantiles(xs, n=10, method="inclusive")
                return " / ".join(f"{q[i]:+.2f}" for i in (0, 4, 8))
            count = sum(g["last_vz_error"] is not None for g in sub)
            kind = "lob" if high else "placed"
            text.append(
                f"|{kind}|{arm}|{len(sub)}|{count}|"
                + "|".join(distribution(k) for k in (
                    "last_vz_error", "median_vz_error", "margin_m"
                )) + "|"
            )
    (ROOT / "LAB.md").write_text("\n".join(text) + "\n")
    print(
        len(rows) * 200,
        "shots,",
        len(goals),
        "untouched long goals,",
        sum(c["n"] for c in bins.values()),
        "delivered estimates",
    )


if __name__ == "__main__":
    matches.report()
    trial_report()
