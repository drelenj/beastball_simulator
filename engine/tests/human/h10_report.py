"""Join completed H10 pass-trial banks by seed. Run h10.py on each download first."""

from h10 import read, write
from pathlib import Path
from statistics import mean, stdev
from collections import Counter
from math import sqrt
import sys


def data(d, group, key="plays"):
    xs = [
        x
        for file in sorted(
            d.glob(group + ("*/" if "/" in group else "*/*/") + key + ".csv")
        )
        for x in read(file.parent, key)
    ]
    rows = {x["seed"]: x for x in xs}
    assert len(xs) == len(rows) > 0
    return rows


def summary(rows):
    a = list(rows)
    return dict(
        n=len(a),
        believed=mean(x["belief"] for x in a),
        intended=sum(x["end"] == "target" for x in a),
        caught=mean(x["end"] == "target" for x in a),
        gap_pp=100 * mean(x["belief"] - (x["end"] == "target") for x in a),
        team=sum(x["end"] in ("target", "other") for x in a),
        loose=sum(x["end"] == "loose" for x in a),
        intercept=sum(x["end"] == "intercept" for x in a),
        long=sum(x["distance"] >= 20 for x in a),
    )


def main(review, study, gate, out):
    prices = []
    bands = []
    terminal = []
    for build, d, k in [
        ("H9", review / "H9", "old"),
        ("lead", review / "base", "old"),
        ("receiver", study / "mate", "old"),
        ("forecast", study / "price", "old"),
        ("both", study / "combined", "old"),
        ("control", gate / "base", "live"),
        ("CX-H10", gate / "final", "live"),
    ]:
        shots = list(read(d, k))
        launched = set(data(d, k, "thrown"))
        assert {x["seed"] for x in shots} == launched
        if build in ("lead", "forecast", "control", "CX-H10"):
            for s in shots:
                cols = [
                    "seed",
                    "id",
                    "distance",
                    "plan",
                    "arc",
                    "ep",
                    "belief",
                    "end",
                    "shorter_m",
                    "shorter_ep",
                    "shorter_p",
                    "partner",
                    "shorter_arc",
                ]
                prices.append(
                    dict(
                        build=build,
                        **{
                            c: s[c] if s["shorter_m"] >= 0 or c in cols[:8] else ""
                            for c in cols
                        },
                    )
                )
        ends = Counter(x["end"] for x in data(d, k).values())
        terminal.append(
            dict(
                build=build,
                starts=sum(ends.values()),
                **{
                    v: ends[v]
                    for v in (
                        "target",
                        "other",
                        "tackle",
                        "boundary",
                        "out",
                        "goal",
                        "ground",
                        "clock",
                    )
                },
                **summary(shots),
            )
        )
        for i in [-1, *range(10)]:
            cell = [r for r in shots if i == -1 or min(int(10 * r["belief"]), 9) == i]
            if cell:
                bands.append(dict(build=build, decile=i, **summary(cell)))
    write(out / "open.csv", terminal)
    write(out / "bands.csv", bands)
    write(out / "alternatives.csv", prices)
    write(out / "diagnosis.csv", read(review / "base", "old"))
    paired = []

    def compare(name, b, f, outcome):
        assert b.keys() == f.keys()
        dif = [int(f[i]["end"] == outcome) - int(b[i]["end"] == outcome) for i in b]
        delta = mean(dif) * 100
        half = 196 * stdev(dif) / sqrt(len(dif))
        paired.append(
            dict(
                fixture=name,
                outcome=outcome,
                n=len(dif),
                base=sum(x["end"] == outcome for x in b.values()),
                final=sum(x["end"] == outcome for x in f.values()),
                added=dif.count(1),
                lost=dif.count(-1),
                delta_pp=delta,
                low=delta - half,
                high=delta + half,
            )
        )

    for src, name, end in [
        ("live", "Open", "target"),
        ("pl", "PL1", "target"),
        ("duo", "PL2", "target"),
        ("cal", "Standing", "target"),
        ("regs/TL1", "TL1", "tackle"),
        ("regs/TL2S", "TL2S", "tackle"),
        ("regs/T2", "T2", "tackle"),
        ("regs/solo", "solo", "goal"),
    ]:

        def subset(build):
            group, _, fixture = src.partition("/")
            records = data(
                gate / build, group + "/" + fixture + "-" if fixture else group
            )
            return {
                i: r for i, r in records.items() if not fixture or r["call"] == fixture
            }

        b, f = map(subset, ("base", "final"))
        compare(name, b, f, end)
        if name == "PL1":
            for j in range(-1, 12):
                test = lambda i: (
                    (i % 10000 - 1) % 12 == j if j >= 0 else (i % 10000 - 1) % 12 != 1
                )
                compare(
                    "other"
                    if j < 0
                    else str(5 * (j // 3 + 1))
                    + "m-"
                    + ["standing", "free", "called"][j % 3],
                    *({i: r for i, r in a.items() if test(i)} for a in (b, f)),
                    end,
                )
    write(out / "pairs.csv", paired)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
