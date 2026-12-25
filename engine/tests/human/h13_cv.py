"""CV1 paired tracking. The receiver's route is not an input to the defender."""

import csv
from pathlib import Path
from statistics import mean, NormalDist
import sys

root, out = map(Path, sys.argv[1:])
names = "slant go out dig post curl long-cross short-cross".split()


def read(bank):
    with (root / bank / "cv1.csv").open() as f:
        return {int(r["seed"]): {k: float(v) for k, v in r.items()} for r in csv.DictReader(f)}


def write(name, data):
    with (out / (name + ".csv")).open("w") as f:
        w = csv.DictWriter(f, fieldnames=data[0], lineterminator="\n")
        w.writeheader()
        for r in data:
            w.writerow({k: round(v, 7) if isinstance(v, float) else v for k, v in r.items()})


def paired_interval(delta):
    # Simultaneous 97.5% Wilson intervals for gains and losses.
    z = NormalDist().inv_cdf(0.9875)

    def wilson(count):
        n = len(delta)
        centre = (count + z * z / 2) / (n + z * z)
        margin = z * (count * (1 - count / n) + z * z / 4) ** 0.5 / (n + z * z)
        return centre - margin, centre + margin

    a, b = wilson(delta.count(1))
    c, d = wilson(delta.count(-1))
    return a - d, b - c


a, b = read("before"), read("after")
assert a.keys() == b.keys() and len(a) == 2608
pairs = []
for key, x in a.items():
    y = b[key]
    assert all(x[k] == y[k] for k in ("corner", "opening", "min_mps", "peak_in"))
    pairs.append(
        dict(
            seed=key,
            route=names[int(x["route"])],
            mirror=int(x["mirror"]),
            cushion=int(x["cushion"]),
            rating=x["rating"],
            runner_delta=y["window_gap"] - x["window_gap"],
            sep_old=x["sep"],
            sep_new=y["sep"],
            deep_old=x["goal_side"],
            deep_new=y["goal_side"],
            reach=x["reach"],
        )
    )
write("cv1_pairs", pairs)
write(
    "cuts",
    [
        dict(
            route=names[int(r["route"])],
            retained=r["min_mps"] / r["peak_in"],
            **{
                k: v
                for k, v in r.items()
                if k not in ("route", "sep", "goal_side", "along", "reach")
            }
        )
        for r in b.values()
        if not r["cushion"]
    ],
)
summary = []
for route in names[:6]:
    for cushion in (1, 3, 6):
        for rate in ("all", 0.5, 0.7, 0.9):
            g = [
                r
                for r in pairs
                if r["route"] == route and r["cushion"] == cushion and rate in ("all", r["rating"])
            ]
            delta = [r["deep_new"] - r["deep_old"] for r in g]
            gap = mean(delta)
            lo, hi = paired_interval(delta)
            summary.append(
                dict(
                    route=route,
                    cushion=cushion,
                    rating=rate,
                    n=len(g),
                    old_m=mean(r["sep_old"] for r in g),
                    new_m=mean(r["sep_new"] for r in g),
                    old_goal=mean(r["deep_old"] for r in g),
                    new_goal=mean(r["deep_new"] for r in g),
                    gain=gap,
                    low=lo,
                    high=hi,
                    old_in_reach=sum(r["sep_old"] <= r["reach"] for r in g),
                    new_in_reach=sum(r["sep_new"] <= r["reach"] for r in g),
                )
            )
write("cv1", summary)
