"""Recompute CX-6R paired choice and contact tables without rerunning live play."""

import csv
import gzip
import statistics as st
from pathlib import Path
from collections import defaultdict

root = Path("audit/native/cx/nulla-r")


def read(p):
    with gzip.open(p, "rt") if p.suffix == ".gz" else p.open() as stream:
        return list(csv.DictReader(stream))


def publish(name, results):
    with (root / (name + ".csv")).open("w", newline="") as out:
        writer = csv.DictWriter(out, results[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(results)


def prices():
    stats = []
    for fixture in ("P1", "PL1"):
        seen = defaultdict(dict)
        for r in read(root / (fixture + "_prices.csv.gz")):
            key = r["seed"], r["ms"], r["receiver"]
            assert r["slot"] not in seen[key]
            seen[key][r["slot"]] = r
        for floor in [1, 0]:
            group = [g for g in seen.values() if int(g["choice"]["floor"]) == floor]
            for variant in ["choice", "direct", "loft", "best_air"]:
                rows = []
                for g in group:
                    air = [g[key] for key in ("direct", "loft") if key in g]
                    opp = (
                        max(air, key=lambda r: float(r["ep"]))
                        if variant == "best_air" and air
                        else g.get(variant)
                    )
                    if opp:
                        rows.append((g["choice"], opp))

                def delta(p, k):
                    return float(p[0][k]) - float(p[1][k])

                stats.append(
                    dict(
                        fixture=fixture,
                        selected_floor=floor,
                        total_choices=len(group),
                        variant=variant,
                        paired=len(rows),
                        **{
                            k: st.mean(float(r[k]) for _, r in rows)
                            for k in [
                                "flight_s",
                                "p_catch",
                                "p_drop",
                                "loose_ep",
                                "ep",
                                "rank",
                            ]
                        },
                        higher_catch=sum(delta(p, "p_catch") > 0 for p in rows),
                        higher_EP=sum(delta(p, "ep") > 0 for p in rows),
                        better_loose=sum(delta(p, "loose_ep") > 0 for p in rows),
                        rank_flips_without_loose=sum(
                            delta(p, "rank") >= 0
                            and delta(p, "rank") - delta(p, "loose_ep") < 0
                            for p in rows
                        )
                    )
                )
    publish("prices", stats)


def intervals():
    strokes = read(root / "shed_attempts.csv.gz")
    last = {}
    intervals = []
    for row in strokes:
        who = row["seed"], row["actor"]
        prior = last.get(who)
        if prior and row["target"] == prior["target"]:
            intervals.append(int(row["ms"]) - int(prior["ms"]))
        last[who] = row
    print("shed", len(strokes), len(intervals), st.quantiles(intervals, n=10))
    assert st.median(intervals) == int(read(root / "solve.csv")[0]["interval_ms"])


def summarize():
    raw = lambda key: read(root / "raw" / (key + ".csv.gz"))

    def save(key):
        publish(key, raw(key))

    for key in ("air", "toe", "reaim", "dive_wrap", "ceiling"):
        save(key)
    cells = []
    for i, x in enumerate(raw("air"), 1):
        n = int(x["reachable"])
        rate = int(x["secure"]) / n
        cells.append(dict(cell=i, **x, rate=rate, at_least_90=int(rate >= 0.90)))
    publish("air", cells)
    bank = [
        r
        for r in raw("bank")
        if r["arm"] == "3" and r["reachable"] == "1" and float(r["catching"]) == 0.7
    ]
    splits = defaultdict(list)
    for row in bank:
        touch, floor = map(int, (row["at_ms"], row["first_floor"]))
        split = "after" if floor >= 0 and (touch < 0 or touch >= floor) else "pre"
        splits[split].append(row)
    publish(
        "legacy",
        [
            dict(
                floor=split,
                reachable=len(group),
                secure=sum(int(x["secure"]) for x in group),
                **{
                    s: sum(r["first"] == s for r in group)
                    for s in ("window", "forearm", "hand", "body", "none")
                }
            )
            for split, group in sorted(splits.items())
        ],
    )
    old = read(root.parent / "nulla/raw/runs.csv.gz")
    new = {(x["body"], x["axis"], x["rating"]): x for x in raw("avoid")}
    cases = [
        new[x["body"], x["axis"], x["rating"]]
        for x in old
        if x["action"] == "avoidance" and x["done"] == "0"
    ]
    assert len(cases) == 31
    publish("avoidance", cases)
    stops = []
    for rail in ["straight", "curve", "cut"]:
        for side in ["0", "1"]:
            group = [
                x
                for x in raw("approach")
                if x["body"] == "1"
                and x["axis"] == "speed"
                and float(x["rating"]) == 0.7
                and x["path"] == rail
                and x["carry_left"] == side
                and x["intercept"] == "1"
            ]
            ground = sum(int(x["ground_ms"]) >= 0 for x in group)
            loose = sum(int(x["loose_ms"]) >= 0 for x in group)
            stops.append(
                dict(
                    path=rail,
                    left=side,
                    n=len(group),
                    contacts=sum(int(x["attempt_ms"]) >= 0 for x in group),
                    tackles=sum(int(x["tackle"]) for x in group),
                    loose=loose,
                    ground=ground,
                    loose_per_ground=loose / ground,
                )
            )
    publish("mirror", stops)
    pairs = defaultdict(list)
    for x in raw("delayed"):
        pairs[x["move"], float(x["rating"])].append(x)
    publish(
        "moves",
        [
            dict(
                move=k,
                rating=r,
                trials=len(group),
                success=sum(int(x["success"]) for x in group),
                **{
                    event: sum(int(x[event + "_ms"]) >= 0 for x in group)
                    for event in ("contact", "hold", "ground", "loss")
                }
            )
            for (k, r), group in sorted(pairs.items())
        ],
    )


if __name__ == "__main__":
    prices()
    intervals()
    summarize()
