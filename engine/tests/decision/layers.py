"""CX-6I. Summarise matched throws, ten independent batches and the regression."""

import csv
import gzip
import sys
from collections import Counter, defaultdict
from math import hypot, sqrt
from pathlib import Path
from statistics import mean, median
from live_report import save, families
from precision_report import archive


def rows(p, name):
    f = p / (name + ".csv")
    with open(f) if f.exists() else gzip.open(str(f) + ".gz", "rt") as inp:
        return list(csv.DictReader(inp))


def lab(root, out):
    b = rows(root, "body")
    f = rows(root, "floating")
    assert len(b) == 1800 + 24 * 80 and len(f) == len(b) * 7
    archive(out, "floating", f)
    archive(out, "body", b)
    paired = defaultdict(set)
    for r in f:
        paired[r["seed"], r["passer"], r["receiver"]].add(
            (r["catching"], r["catchable"])
        )
    assert all(len(s) == 7 and len(set(v for _, v in s)) == 1 for s in paired.values())
    assert len(paired) == len(b)
    groups = []
    for c in sorted({x["catching"] for x in f}):
        cell = [
            x
            for x in f
            if x["passer"] == x["receiver"] == "4"
            and x["catching"] == c
            and int(x["catchable"])
        ]
        secure = sum(int(x["secure"]) for x in cell)
        groups.append(
            dict(
                catching=c,
                n=len(cell),
                secure=secure,
                rate=secure / len(cell),
                median_gap=median(float(x["gap"]) for x in cell),
                median_set_ms=median(int(x["margin_ms"]) for x in cell),
                median_error=median(
                    float(x["belief"]) for x in cell if float(x["belief"]) >= 0
                ),
                unseen=sum(float(x["belief"]) < 0 for x in cell),
            )
        )
    save(out, "FH", groups)
    groups = []
    fh = {
        (x["seed"], x["passer"], x["receiver"]): int(x["secure"])
        for x in f
        if float(x["catching"]) == 0.7
    }
    for i in range(9):
        for j in range(9):
            cell = [r for r in b if int(r["passer"]) == i and int(r["receiver"]) == j]
            eligible = [r for r in cell if int(r["reachable"])]
            secured = sum(int(r["secure"]) for r in eligible)

            def rate(key):
                return mean(int(r[key]) for r in cell)

            groups.append(
                dict(
                    passer=i,
                    receiver=j,
                    n=len(cell),
                    reachable=len(eligible),
                    secured_reachable=secured,
                    conditional=secured / len(eligible) if eligible else "",
                    completion=rate("secure"),
                    body_first=rate("body"),
                    forearm_first=rate("forearm"),
                    solid_hand=rate("solid_hand"),
                    back_or_edge=rate("back_or_edge"),
                    palm_contacts=rate("window")+rate("solid_hand")-rate("back_or_edge"),
                    unreachable=1 - rate("reachable"),
                    window=rate("window"),
                    FH_minus_body=mean(fh[r["seed"], str(i), str(j)] for r in cell)
                    - rate("secure"),
                )
            )
    save(out, "builds", groups)


def compare(roots, label, tables):
    def collect(key):
        return [r for p in roots for r in rows(p, key)]

    plays = collect("plays")
    n = len(plays)
    assert len({r["seed"] for r in plays}) == n == 42 * len(roots)
    shots = collect("shots")
    passes = collect("passes")
    pred = collect("predictions")
    arms = collect("live_arms")
    track = collect("tracking")
    responses = collect("responses")
    for k in ("plays", "shots", "passes", "leads", "lunges", "dives", "predictions"):
        tables[k].extend(dict(sample=label, **r) for r in collect(k))
    for x in collect("leads"):

        def match(r):
            return x["seed"] == r["seed"] and x["release"] == r.get(
                "release_ms", r.get("release")
            )

        arm = next(r for r in arms if match(r) and r["arm"] == "d")
        flight = next(r for r in passes if match(r))
        timeline = [r for r in track if match(r) and r["id"] == x["receiver"]]
        tables["choices"].extend(
            dict(sample=label, **r) for r in responses
            if match(r) and r["id"] == x["receiver"]
        )
        tables["paths"].extend(dict(sample=label, **r) for r in timeline)

        def distance(r, prefix=""):
            return hypot(*(float(x["t" + k]) - float(r[prefix + k]) for k in "xy"))

        tables["receivers"].append(
            dict(
                sample=label,
                seed=x["seed"],
                release=x["release"],
                id=x["receiver"],
                route=x["route"],
                forecast_gap=distance(x, "f") if float(x["eta"]) else "",
                delivered_before_release_ms=(
                    int(x["release"]) - int(x["delivery"])
                    if int(x["delivery"])>=0 else ""
                ),
                actual_release_gap=distance(x, "initial_"),
                min_gap=min(map(distance, timeline), default=""),
                meet_frames=sum(
                    families[int(r["choice"])].strip() == "Meet" for r in timeline
                ),
                frames=len(timeline),
                set_margin=flight["ready_margin_ms"],
                reachable=arm["reachable"],
                oracle_gap=arm["oracle_lower_m"],
                outcome=flight["outcome"],
            )
        )
    # The context is captured at initiation. Read the final impulse and
    # velocity from the same ledger entry after separation or end of play.
    grouped = defaultdict(list)
    for r, w in zip(collect("strike_context"), collect("heads"), strict=True):
        assert all(r[k] == w[k] for k in ["seed", "ms", "actor", "target", "source"])
        for k in ("impulse_Ns", "head_delta_v", "destination"):
            r[k] = w[k]
        tables["contacts"].append(dict(sample=label, **r))

        def idx(t):
            return int(t[2:]) + 13 * (t[0] == "B")

        grouped[r["seed"], *sorted([idx(r["actor"]), idx(r["target"])])].append(r)
    result = []
    for e in collect("incidents"):
        subset = [
            r
            for r in grouped[e["seed"], int(e["a"]), int(e["b"])]
            if int(e["start_ms"]) <= int(r["ms"]) <= int(e["end_ms"])
        ]
        first = next((r for r in subset if int(r["initiated"])), subset[0])
        assert int(e["flagrant"]) == max(int(r["flagrant"]) for r in subset)
        peaks = {
            key: max(
                float(r[key])
                for r in subset
                if not int(e["flagrant"]) or int(r["flagrant"])
            )
            for key in ("impulse_Ns", "head_delta_v")
        }
        result.append(
            dict(
                sample=label,
                **e,
                movement=first["movement"],
                state=first["state"],
                seen=first["seen"],
                **peaks,
            )
        )
    tables["episodes"].extend(result)
    for (kind, move, state), count in sorted(
        Counter(
            (
                "team"
                if int(x["teammates"])
                else "flagrant"
                if int(x["flagrant"])
                else "other",
                x["movement"],
                x["state"],
            )
            for x in result
        ).items()
    ):
        tables["states"].append(
            dict(sample=label, kind=kind, movement=move, state=state, n=count)
        )
    for kind, key, limit in [
        ("team", "teammates", 0.02),
        ("flagrant", "flagrant", 0.01),
    ]:
        for metric in ("impulse_Ns", "head_delta_v"):
            values = [r[metric] for r in result if int(r[key])]
            cut = next(
                x
                for x in sorted({0, *values})
                if sum(v > x for v in values) <= limit * n
            )
            tables["severity"].append(
                dict(
                    sample=label,
                    kind=kind,
                    metric=metric,
                    n=len(values),
                    rate=len(values) / n,
                    strict_cut=cut,
                )
            )
            for x in sorted({0, *values}):
                k = sum(v > x for v in values)
                tables["curves"].append(
                    dict(
                        sample=label,
                        kind=kind,
                        metric=metric,
                        above=x,
                        count=k,
                        rate=k / n,
                    )
                )
    for key in ["catch", "intercept", "drop", "boundary", "goal", "tackle", "strip"]:
        group = [x for x in pred if x["type"] == key]
        ps = [float(x["p"]) for x in group]
        if not ps:
            continue
        y = mean(int(x["actual"]) for x in group)
        se = sqrt(sum(p * (1 - p) for p in ps)) / len(ps)
        tables["D3"].append(
            dict(
                sample=label,
                outcome=key,
                n=len(ps),
                forecast=mean(ps),
                actual=y,
                se=se,
                result="PASS" if abs(mean(ps) - y) <= 2 * se else "MISS",
            )
        )

    def saves(kind):
        return sum(
            x["outcome"] != "goal" and x["keeper_contact"] == kind for x in shots
        )

    mix = Counter(x["arc"] for x in collect("launches") if x["kind"] == "shot")
    tables["summary"].append(
        dict(
            sample=label,
            n=n,
            passes=len(passes),
            complete=sum(x["outcome"].startswith("A:") for x in passes),
            reachable=sum(int(x["reachable"]) for x in arms if x["arm"] == "d"),
            carries=sum(x["type"] == "tackle" for x in pred),
            tackles=sum(x["end"] == "tackle" for x in plays),
            shots=len(shots),
            goals=sum(x["outcome"] == "goal" for x in shots),
            hand=saves("hand"),
            body=saves("body"),
            save_rate=(saves("hand") + saves("body")) / len(shots),
            direct=mix["0"],
            high=mix["1"],
            bounce=mix["2"],
            dives_per_play=len(collect("dives")) / n,
            lunges_per_play=len(collect("lunges")) / n,
            flagrant=sum(int(x["flagrant"]) for x in result),
            team=sum(int(x["teammates"]) for x in result),
        )
    )


if __name__ == "__main__":
    root, out = map(Path, sys.argv[1:3])
    lab(root / "fullgrid", out)
    tables = defaultdict(list)
    before = rows(root / "baselinegrid", "body")
    after = rows(root / "fullgrid", "body")
    archive(out, "body_before", before)
    for a,b in zip(before,after,strict=True):
        assert all(a[key]==b[key] for key in ("seed","route","m","passer","receiver"))
    for name,data in [("old",before),("new",after)]:
        for group in ("p50","all"):
            cell = [r for r in data if group=="all" or r["passer"]==r["receiver"]=="4"]
            tables["paired"].append(dict(
                motor=name,group=group,n=len(cell),
                **{k:sum(int(r[k]) for r in cell) for k in (
                    "reachable","body","forearm","solid_hand","window","secure"
                )},
                secure_reachable=sum(int(r["secure"]) * int(r["reachable"]) for r in cell)
            ))
    for name in ("P1","P1_catch","P1_arms"):
        archive(out,name,rows(root/"proof",name))

    compare([root / "old"], "overlap", tables)
    compare([root / "reposition"], "reposition", tables)
    compare([root / "r0"], "first42", tables)
    compare([root / f"r{i}" for i in range(10)], "expanded", tables)
    for key, data in tables.items():
        (archive if key in ("contacts", "paths", "dives", "predictions") else save)(
            out, key, data
        )
