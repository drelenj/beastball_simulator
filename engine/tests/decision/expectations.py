"""Batch refit. Each invocation reads completed, disjoint D10 training logs.
Use one generation of expectations for the whole next run.
"""

from pathlib import Path
from collections import defaultdict
from statistics import mean, stdev
from math import sqrt
import sys, json
from layers import rows, save


def refit(paths, previous, output):
    def collect(k):
        return [x for root in paths for x in rows(root, k)]

    # Measurements at release, never future trajectory samples as predictors.
    plays = collect("plays")
    deep = {int(x["seed"]) for x in plays if int(x["line"]) <= 80}
    shot = collect("shots")
    calls = collect("commit")
    carries = collect("spells")
    leads = collect("leads")
    tracking = collect("tracking")
    cells = defaultdict(list)
    for x in shot:
        cells["save", float(x["metres"]) >= 20].append(
            int(x["keeper_contact"] != "none" and x["outcome"] != "goal")
        )
    for x in calls:
        cells["commit", int(x["seed"]) in deep].append(int(x["finish"]))
        if int(x["finish"]):
            cells["strip", int(x["seed"]) in deep].append(int(x["strip"]))
    for x in carries:
        for key in ("tackle", "strip"):
            cells[key + "_rate", bool(int(x["deep"]))].append(int(x[key]))
    response = {
        (x["seed"], x["release"], x["id"]) for x in tracking if x["choice"] == "21"
    }
    for x in leads:
        cells["respond", bool(int(x["route"]))].append(
            int((x["seed"], x["release"], x["receiver"]) in response)
        )
    estimates = []

    def record(k, b, arr, value, se):
        name = f"{k}_{int(b)}"
        delta = abs(value - previous[name]) if name in previous else None
        estimates.append(
            dict(
                name=name,
                n=len(arr),
                value=value,
                se=se,
                change=delta,
                stable=delta < se if delta is not None else False,
            )
        )
        return value

    with (output / "expectations-v1.txt").open("w") as file:
        for b in (False, True):
            values = []
            for key in (
                "save",
                "commit",
                "strip",
                "respond",
                "tackle_rate",
                "strip_rate",
            ):
                data = cells[key, b]
                # Pool an empty cell, otherwise Jeffreys binomial estimator.
                if not data:
                    data = cells[key, not b]
                mu = (sum(data) + 0.5) / (len(data) + 1)
                values.append(
                    record(key, b, data, mu, sqrt(mu * (1 - mu) / (len(data) + 2)))
                )
            print(*values, file=file)
        # One-step Bellman targets on the D10 starting support.
        seed = {}
        with open("engine/rules/epv-v1.txt") as raw:
            next(raw)
            for s in raw:
                p, c, t, y, i, g, n = s.split()
                seed[tuple(map(int, (p, c, t, y, i)))] = (float(g), float(n))

        def value(p, x, own, c=0):
            i = min(19, max(0, int(x // 5)))
            return seed[p, c, 1, 0, i][own] + previous.get(f"ep_{i}", 0)

        rewards = defaultdict(list)
        for x in plays:
            end = x["end"]
            spot = float(x["x"])
            start = int(x["line"])
            if end == "goal":
                v = sum(
                    float(y["points"]) for y in shot if y["seed"] == x["seed"]
                ) - value(2, 40, False)
            elif end in ("ground", "tackle"):
                v = value(1, spot, True, int(end == "tackle"))
            else:
                v = -value(1, 100 - spot, False)
            i = start // 5
            rewards[i].append(v - seed[2 if int(x["snap40"]) else 1, 0, 1, 0, i][1])
        prior = json.loads(Path("audit/native/atlas51/epv.json").read_text())["priors"][
            "scrim"
        ]["weight"]
        for i, ys in sorted(rewards.items()):
            # Retain the phase prior weight from the seed estimator.
            posterior = ys + [0.0]
            se = stdev(posterior) / sqrt(len(posterior))
            print(i, record("ep", i, ys, sum(ys) / (len(ys) + prior), se), file=file)
    save(output, "fit", estimates)
    print(len(plays), sum(x["stable"] for x in estimates), "stable of", len(estimates))


if __name__ == "__main__":
    dest = Path(sys.argv[1])
    dest.mkdir(parents=True, exist_ok=True)
    prev = (
        {x["name"]: float(x["value"]) for x in rows(Path(sys.argv[2]), "fit")}
        if sys.argv[2] != "-"
        else {}
    )
    roots = list(map(Path, sys.argv[3:]))
    refit(roots, prev, dest)
