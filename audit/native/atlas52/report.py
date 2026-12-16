"""python -m audit.native.atlas52.report [--regenerate --lanes N]"""

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from math import sqrt
import csv
from . import diagnosis, outcomes, lab, observe, heldout, sight
from .observe import ROOT, load


def regenerate(job):
    op, *args = job
    if op == "lab":
        lab.shard(*args)
        lab.shard(*args, returning=1)
    elif op == "held":
        heldout.run_one(*args)
    else:
        observe.play(*args)
        if len(args) == 2:
            sight.probe(*args)


def lab_table():
    records = {}
    for lane in range(80):
        for j, counts in load(ROOT / "lab" / f"{lane}.gz").items():
            assert int(j) % 80 == lane and int(j) not in records
            records[int(j)] = counts
        for j, counts in load(ROOT / "heading" / f"{lane}.gz").items():
            assert int(j) % 80 == lane
            records[int(j)].update(counts)
    assert len(records) == len(lab.GRID)
    rows = []
    names = (
        "power",
        "accuracy",
        "range_m",
        "angle",
        "speed_fraction",
        "elevation",
        "start",
    )
    reasons = (
        "secure",
        "body",
        "parry",
        "no_save",
        "save_no_touch",
        "launch_miss",
        "boundary",
        "frame",
        "stopped",
        "ZR-1",
        "limit",
        "no_solution",
    )
    for j, cell in enumerate(lab.GRID):
        for arm in ("returning", *lab.ARMS):
            c = Counter(records[j][arm])
            assert sum(c[k] for k in reasons) == 200, (j, arm, c)
            assert c["goal"] == sum(
                c[k]
                for k in ("no_save", "launch_miss", "save_no_touch", "redirected_in")
            )
            assert 0 <= c["save"] <= c["target"] <= 200
            assert arm == "pitch" or c["target"] == records[j]["baseline"]["target"]
            n = 200 - c["no_solution"]
            rows.append(
                dict(
                    cell=j,
                    arm=arm,
                    **dict(zip(names, cell)),
                    n=n,
                    **{
                        k: c[k]
                        for k in ("target", "goal", "save", "redirected_in", *reasons)
                    },
                    on_target_rate=c["target"] / n if n else None,
                    goal_rate=c["goal"] / n if n else None,
                    save_rate=c["save"] / c["target"] if c["target"] else None,
                )
            )
    diagnosis.table("lab_cells.csv", rows)
    text = [
        "# Isolated Keeper trials",
        "",
        "Each row pools the same controlled cells across throwers, speeds and bearings. Goal percentages include deflections in. Save percentage uses unopposed on-target shots as denominator. SE is the independent-trial standard error in percentage points from the cell variances, conditional on this grid.",
        "",
        "Returning starts with gaze back toward the net. Baseline starts facing the field and serves as the field-facing reset prototype for that contrast. Pitch and course each change only baseline. The high branch is a lab stress case. The placed-only tables use the two lower trajectories available to a Native thrower.",
        "",
    ]
    for title, fn in [
        ("All trajectories", lambda r: True),
        ("Placed only", lambda r: r["elevation"] != "lob"),
        ("Lob only", lambda r: r["elevation"] == "lob"),
        (
            "Positioned, placed only",
            lambda r: r["elevation"] != "lob" and r["start"] == "position",
        ),
        (
            "On line, placed only",
            lambda r: r["elevation"] != "lob" and r["start"] == "line",
        ),
    ]:
        text += [
            "## " + title,
            "",
            "|Range m|Arm|Shots|On target %|Saved %|Goals|Goals % ± SE|No save intent, goal|Save intent, untouched goal|Deflected in|",
            "|--:|---|--:|--:|--:|--:|--:|--:|--:|--:|",
        ]
        for d in [*range(10, 101, 10), "60+"]:
            for arm in ("returning", *lab.ARMS):
                subset = [
                    r
                    for r in rows
                    if r["arm"] == arm
                    and fn(r)
                    and (r["range_m"] == d or (d == "60+" and r["range_m"] >= 60))
                ]

                def total(k):
                    return sum(r[k] for r in subset)

                n = total("n")
                se = (
                    sqrt(
                        sum(
                            r["goal"] * (r["n"] - r["goal"]) / (r["n"] - 1)
                            for r in subset
                            if r["n"]
                        )
                    )
                    * 100
                    / n
                )
                saved = (
                    ("%.2f" % (100 * total("save") / total("target")))
                    if total("target")
                    else "—"
                )
                text.append(
                    f"|{d}|{arm}|{n}|{100 * total('target') / n:.2f}|{saved}|{total('goal')}|{100 * total('goal') / n:.2f} ± {se:.2f}|{total('no_save')}|{total('save_no_touch') + total('launch_miss')}|{total('redirected_in')}|"
                )
        text.append("")
    (ROOT / "LAB.md").write_text("\n".join(text))


def match_table():
    with (ROOT / "shots.csv").open() as f:
        rows = list(csv.DictReader(f))
    text = [
        "# Match observations",
        "",
        "All releases regardless of which action won the menu. Central values are medians over nonmissing rows. “On” uses the unopposed whole-ball projection. “Untouched” means no contact by the defending Keeper before the terminal event.",
        "",
    ]
    for arm in ("PC9", "EB8"):
        text += [
            "## " + arm,
            "",
            "|Range m|Shots|On %|Goals|Goals %|Untouched goals|Keeper contact|First save ms|Keeper depth m at release|Closest 3D margin m|",
            "|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|",
        ]
        for band in [*range(0, 111, 10), "60+", "all"]:
            sub = [
                r
                for r in rows
                if r["config"] == arm
                and (
                    band == "all"
                    or (band == "60+" and float(r["distance"]) >= 60)
                    or (
                        isinstance(band, int)
                        and band <= float(r["distance"]) < band + 10
                    )
                )
            ]
            if not sub:
                continue

            def total(k):
                return sum(int(r[k]) for r in sub)

            def med(k):
                from statistics import median

                vals = [float(r[k]) for r in sub if r[k] != ""]
                return f"{median(vals):.2f}" if vals else "—"

            direct = sum(int(r["goal"]) and not int(r["contact"]) for r in sub)
            text.append(
                f"|{band}|{len(sub)}|{total('on_target') * 100 / len(sub):.2f}|{total('goal')}|{total('goal') * 100 / len(sub):.2f}|{direct}|{total('contact')}|{med('save_ms')}|{med('depth')}|{med('closest_margin')}|"
            )
        text += [
            "",
            "### Untouched goals from 60 m or farther",
            "",
            "|Seed|N|No moving course|Moving, no save|Save after passage|No step|Step|Launch|Below hands|Above hands|Outside 3D|Inside, unsecured|Ineligible|Missing|",
            "|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|",
        ]
        for seed in [*sorted({r["seed"] for r in rows if r["config"] == arm}), "all"]:
            part = [
                r
                for r in rows
                if r["config"] == arm
                and (r["seed"] == seed or seed == "all")
                and float(r["distance"]) >= 60
                and r["goal"] == "1"
                and r["contact"] == "0"
            ]
            c = Counter(r[k] for r in part for k in ("choice", "reason"))
            text.append(
                f"|{seed}|{len(part)}|"
                + "|".join(
                    str(c[k])
                    for k in (
                        "no_moving_course",
                        "no_save",
                        "after_passage",
                        "no_step",
                        "step",
                        "launch",
                        "below_hands",
                        "above_hands",
                        "outside_3d",
                        "inside_unsecured",
                        "ineligible",
                        "no_sample",
                    )
                )
                + "|"
            )
        text += [""]
    (ROOT / "MATCHES.md").write_text("\n".join(text))


def main():
    p = argparse.ArgumentParser(__doc__)
    p.add_argument("--regenerate", action="store_true")
    p.add_argument("--lanes", type=int, default=4)
    a = p.parse_args()
    if a.regenerate:
        jobs = [
            ("observe", arm, n)
            for arm, count in [("PC9", 4), ("EB8", 2)]
            for n in range(1, count + 1)
        ]
        jobs += [("observe", "EB8", 1, -1)]
        jobs += [("held", j, i) for j in range(2) for i in range(1, 5)]
        jobs += [("lab", i, 80) for i in range(80)]
        with ProcessPoolExecutor(a.lanes) as pool:
            list(pool.map(regenerate, jobs))
    diagnosis.report()
    match_table()
    outcomes.report()
    lab_table()


if __name__ == "__main__":
    main()
