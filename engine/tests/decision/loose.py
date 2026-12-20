"""Replay CX-6L with only the first loose instant and adjudicated endpoint added.
No continuation or observation is read by the online policy.
"""

from collections import defaultdict
from statistics import mean, stdev
from pathlib import Path
import sys

from layers import rows, save


def collect(paths):
    events = []
    for path in paths:
        plays = {p["seed"]: p for p in rows(path, "plays")}
        for e in rows(path, "loose"):
            e.update(end=plays[e["seed"]]["end"])
            e["near"] = int(float(e["own"]) <= float(e["other"]))
            e["zone"] = max(0, min(4, int(float(e["x"]) // 20)))
            e["old"] = float(e["prior_own" if e["near"] else "prior_other"])
            e["net"] = float(e["points"]) + float(e["next"])
            events.append(e)
    return events


def cells(events):
    groups = defaultdict(list)
    for e in events:
        groups[e["near"], e["zone"]].append(e)
    return groups


def fit(events):
    # Fit a separate pooled mean for each nearest side.
    # Leave one play out for the backtest. Sparse zones borrow the
    # precision of that pooled estimate via random-effects shrinkage.
    table = {}
    for side in [0, 1]:
        ys = [x for x in events if x["near"] == side] or events
        means = [x["net"] for x in ys]
        pooled = mean(means)
        var = stdev(means) ** 2 if len(ys) > 1 else 0
        bands = cells(ys)
        rates = [mean(x["net"] for x in row) for row in bands.values()]
        between = (
            max(0, stdev(rates) ** 2 - mean(var / len(row) for row in bands.values()))
            if len(rates) > 1
            else 0
        )
        for z in range(5):
            row = bands[side, z]
            w = between / (between + var / len(row)) if between and row else 0
            table[side, z] = (
                pooled + w * (mean(x["net"] for x in row) - pooled) if row else pooled
            )
    return table


def report(ev, out, tag):
    summaries = []
    for key, events in [("all", ev)] + [
        (t, [e for e in ev if e["origin"].startswith(t)])
        for t in ("pass", "shot", "strip")
    ]:
        for (near, zone), group in sorted(cells(events).items()):

            def avg(k):
                return mean(float(x[k]) for x in group)

            summaries.append(
                dict(
                    source=key,
                    nearest="offence" if near else "defence",
                    from_m=20 * zone,
                    n=len(group),
                    own_recovery=sum(x["recovery"].startswith("A") for x in group),
                    other_recovery=sum(x["recovery"].startswith("B") for x in group),
                    old=avg("old"),
                    observed_points=avg("points"),
                    continuation=avg("next"),
                    net=avg("net"),
                    se=stdev(x["net"] for x in group) / len(group) ** 0.5
                    if len(group) > 1
                    else "",
                    estimate=avg("estimate"),
                    cross=avg("cross"),
                )
            )
    save(out, tag + "_events", ev)
    save(out, tag + "_zones", summaries)
    print(
        tag,
        len(ev),
        len(set(x["seed"] for x in ev)),
        sum(x["origin"].startswith("pass") for x in ev),
    )
    for s in ["old", "net", "cross", "estimate"]:
        print(s, mean(e[s] for e in ev), mean(abs(e[s] - e["net"]) for e in ev))


if __name__ == "__main__":
    dest = Path(sys.argv[1])
    base = Path(sys.argv[2])
    paths = [base / str(i) for i in range(10)]
    assert sum(len(rows(p, "plays")) for p in paths) == 420
    ev = collect(paths)

    def rebound(e):
        return e["origin"].startswith("shot")

    def apply(table, e):
        x = min(4, max(0, float(e["x"]) / 20 - 0.5))
        j = int(x)
        a = table[e["near"], j]
        return a + (x - j) * (table[e["near"], min(j + 1, 4)] - a)

    tables = []
    with (dest / "loose-v1.txt").open("w") as out:
        print(20, 5, file=out)
        for shot in (False, True):
            group = [e for e in ev if rebound(e) == shot]
            table = fit(group)
            tables.append(table)
            for side in range(2):
                print(*(table[side, i] for i in range(5)), file=out)
            for e in group:
                e["estimate"] = apply(table, e)
                e["cross"] = apply(fit([x for x in group if x["seed"] != e["seed"]]), e)
    report(ev, dest, "loose_L")
    if len(sys.argv) > 3:
        ev = collect([Path(sys.argv[3]) / f"r{i}" for i in range(10)])
        for e in ev:
            e["cross"] = e["estimate"] = apply(tables[rebound(e)], e)
        report(ev, dest, "loose_M")
