"""Read H13 workflow artifacts. Pair by seed, score the play to its whistle."""

from collections import Counter, defaultdict
import csv
from functools import lru_cache
from pathlib import Path
from statistics import mean, stdev, median
import sys

root, dest = map(Path, sys.argv[1:3])
cards = ["slant-go", "out-dig", "curl-post", "cross-over"]
routes = "slant go out dig post curl long-cross short-cross".split()


def route(r):
    return routes[2 * int(r["card"]) + int(r["receiver"])]


def emit(key, rows):
    with (dest / (key + ".csv")).open("w") as f:
        w = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: round(v, 6) if isinstance(v, float) else v for k, v in r.items()})


def read(label, key):
    bank, drill = label.split("/")
    for f in sorted((root / bank / drill).glob("*/" + key + ".csv")):
        with f.open() as fp:
            yield from csv.DictReader(fp)


def idx(label, key):
    rows = list(read(label, key))
    d = {int(r["seed"]): r for r in rows}
    assert len(rows) == len(d), (label, key)
    return d


def ci(diff):
    d = mean(diff)
    h = 1.96 * stdev(diff) / len(diff) ** 0.5
    return dict(delta=d, low=d - h, high=d + h)


@lru_cache(None)
def outcomes(tag):
    data = idx(tag, "plays")
    value = idx(tag, "value")
    catches = Counter()
    team = Counter()
    for r in read(tag, "caught"):
        s = int(r["seed"])
        catches[s] += r["outcome"] == "target"
        team[s] += 1
    count = Counter(int(r["seed"]) for r in read(tag, "thrown"))
    result = {}
    for seed, r in sorted(data.items()):
        end = r["end"]
        if not value:
            catches[seed] = int(end == "target")
            team[seed] = int(end in ("target", "other"))
        v = value.get(seed, {})
        result[seed] = dict(
            seed=seed,
            card=cards[int(v["card"])] if v else "",
            end=end,
            ep=float(v.get("ep", 0)),
            throws=count[seed],
            passing=int(count[seed] > 0),
            intended=catches[seed],
            target_starts=int(catches[seed] > 0),
            team=team[seed],
            caught_starts=int(team[seed] > 0),
            after_catch_goal=int(team[seed] > 0 and end == "goal"),
            runs=int(v.get("run", 0)),
            sacks=int(v.get("sack", 0)),
            prepass_sack=int(not count[seed] and int(v.get("sack", 0))),
            turnovers=int(v.get("turnover", 0)),
        )
    return result


def report():
    summary = []
    trials = []
    paired = []
    forecasts = []
    reads = []
    defence = []
    reg = []
    conversion = []
    tags = ["old/frozen-a", "eval/real-a", "eval/real-c", "eval/called-a", "eval/called-c"]
    for tag in tags + ["eval/jog-c", "eval/live-x"]:
        data = outcomes(tag)
        assert len(data) == (480 if "jog" in tag else 960), tag
        trials.extend(dict(build=tag, **row) for row in data.values())
        for card in (["all"] + cards if tag in tags else ["all"]):
            g = [r for r in data.values() if card == "all" or card == r["card"]]
            ends = Counter(r["end"] for r in g)
            summary.append(
                dict(
                    build=tag,
                    card=card,
                    n=len(g),
                    ep=mean(r["ep"] for r in g),
                    **{k: sum(r[k] for r in g) for k in list(g[0])[4:]},
                    **{
                        k: ends[k]
                        for k in (
                            "goal",
                            "loose",
                            "ground",
                            "tackle",
                            "boundary",
                            "intercept",
                            "strip",
                            "clock",
                        )
                    }
                )
            )
        if tag == tags[0]:
            continue
        # Only link to an official catch after the release of this pass.
        throws = {(r["seed"], r["ms"]): float(r["belief"]) for r in read(tag, "thrown")}
        order = idx(tag, "progression")
        caught = defaultdict(list)
        for r in read(tag, "caught"):
            caught[r["seed"]].append(r)
        arm = defaultdict(list)
        by_key = {}
        for r in read(tag, "training"):
            key = (r["seed"], r["ms"])
            assert key in throws and key not in by_key
            by_key[key] = r
            arm[r["seed"]].append(key)
        assert throws.keys() == by_key.keys()
        records = []
        for seed, keys in arm.items():
            hits = caught[seed]
            for i, key in enumerate(keys):
                stop = int(keys[i + 1][1]) if i + 1 < len(keys) else float("inf")
                y = any(
                    r["outcome"] == "target" and int(key[1]) <= int(r["ms"]) < stop for r in hits
                )
                if not order:
                    y = bool(data[int(seed)]["intended"])
                records.append((throws[key], y))
        assert sum(y for p, y in records) == sum(r["intended"] for r in data.values()), tag
        for band in ["all", *range(10)]:
            g = [(p, y) for p, y in records if band == "all" or min(9, int(p * 10)) == band]
            if not g:
                continue
            y = sum(int(y) for p, y in g)
            b = mean(p for p, y in g)
            forecasts.append(
                dict(
                    build=tag,
                    decile=band,
                    n=len(g),
                    believed=b,
                    caught=y,
                    actual=y / len(g),
                    gap_pp=100 * (b - y / len(g)),
                )
            )
        if tag not in tags:
            continue
        spots = defaultdict(dict)
        for z in read(tag, "spots"):
            spots[(z["event"], z["seed"], z["ms"])][z["id"]] = z
        for event in ["throw", "catch"]:
            frames = [v for k, v in spots.items() if k[0] == event]
            defence.append(
                dict(
                    build=tag,
                    event=event,
                    n=len(frames),
                    deep_back_or_stationary=sum(float(g["B:03"]["vx"]) >= 0 for g in frames),
                    rush_on_passer=sum(g["B:02"]["partner"] == "A:01" for g in frames),
                    mark0=sum(g["B:00"]["partner"] == "A:00" for g in frames),
                    mark1=sum(g["B:01"]["partner"] == "A:02" for g in frames),
                )
            )
        choices = {}
        for r in read(tag, "progress"):
            launch = arm.get(r["seed"])
            if launch and int(r["ms"]) < int(launch[0][1]):
                choices[r["seed"]] = r
        for i, card in enumerate(cards):
            players = [r for r in order.values() if int(r["card"]) == i]
            r = players[0]
            first = "A:0" + str(int(r["first"]) * 2)
            concept = "A:0" + str(int(r["concept_man"]) * 2)
            sent = [arm[o["seed"]][0] for o in players if arm[o["seed"]]]
            decision = [choices[k[0]] for k in sent if k[0] in choices]
            both = [
                v for v in decision if min(float(v[x]) for x in ("first_ep", "second_ep")) > -1e6
            ]
            gaps = [float(r["second_ep"]) - float(r["first_ep"]) for r in both]
            reads.append(
                dict(
                    build=tag,
                    card=card,
                    first=first,
                    concept=concept,
                    opens0=r["opens0"],
                    opens1=r["opens1"],
                    n=len(players),
                    first_throws=len(sent),
                    to_first=sum(by_key[k]["partner"] == first for k in sent),
                    to_concept=sum(by_key[k]["partner"] == concept for k in sent),
                    both_available=len(both),
                    later_higher=sum(r > 0 for r in gaps),
                    later_minus_first_median=median(gaps) if gaps else None,
                    before_open=sum(int(k[1]) < int(r["opens" + r["first"]]) for k in sent),
                    median_ms=median([int(k[1]) for k in sent]) if sent else "",
                )
            )
    emit("scores", summary)
    emit("by_start", trials)
    emit("forecast", forecasts)
    emit("reads", reads)
    emit("coverage", defence)
    for a, b in [(2, 4), (1, 3), (3, 4), (0, 4), (1, 2), (0, 2)]:
        va, vb = outcomes(tags[a]), outcomes(tags[b])
        assert va.keys() == vb.keys()
        for card in ["all"] + cards:
            keys = [s for s in va if card == "all" or va[s]["card"] == card]
            assert all(va[s]["card"] == vb[s]["card"] for s in keys)
            if a in (1, 2) and b == a + 2:
                # Difference of two ratios of means with paired influence functions.
                def conditional(data):
                    n = sum(data[k]["caught_starts"] for k in keys)
                    y = sum(data[k]["after_catch_goal"] for k in keys)
                    q = y / n
                    return (
                        n,
                        y,
                        q,
                        [
                            (data[k]["after_catch_goal"] - q * data[k]["caught_starts"])
                            * len(keys)
                            / n
                            for k in keys
                        ],
                    )

                m, x, p, dx = conditional(va)
                n, y, q, dy = conditional(vb)
                span = 1.96 * stdev([j - i for i, j in zip(dx, dy)]) / len(keys) ** 0.5
                conversion.append(
                    dict(
                        arm=tags[b],
                        card=card,
                        base_starts=m,
                        base_goals=x,
                        base_rate=p,
                        called_starts=n,
                        called_goals=y,
                        called_rate=q,
                        delta=q - p,
                        low=q - p - span,
                        high=q - p + span,
                    )
                )
            for metric in [
                "after_catch_goal",
                "ep",
                "intended",
                "target_starts",
                "team",
                "throws",
                "runs",
                "sacks",
            ]:
                x, y = ([data[s][metric] for s in keys] for data in (va, vb))
                paired.append(
                    dict(
                        reference=tags[a],
                        build=tags[b],
                        card=card,
                        n=len(keys),
                        metric=metric,
                        ref=mean(x),
                        current=mean(y),
                        **ci([j - i for i, j in zip(x, y)])
                    )
                )
    emit("paired", paired)
    emit("conversion", conversion)
    for tag in "jog-c live-x single-x cal-x duo-x TL1-x TL2S-x T2-x solo-x".split():
        x, y = (outcomes(t + "/" + tag) for t in ("old", "eval"))
        assert x and x.keys() == y.keys()
        for k in (
            ["tackle"]
            if tag.startswith("T")
            else ["goal"] if tag == "solo-x" else ["target_starts", "caught_starts"]
        ):

            def n(data):
                return sum(
                    r["end"] == k if k in ("tackle", "goal") else r[k] for r in data.values()
                )

            ctrl = outcomes("control/" + tag)
            if ctrl:
                assert x.keys() == ctrl.keys()
            reg.append(
                dict(
                    drill=tag,
                    n=len(x),
                    metric=k,
                    H12=n(x),
                    old_mark=n(ctrl) if ctrl else "",
                    H13=n(y),
                    delta_pp=100 * (n(y) - n(x)) / len(x),
                )
            )
    emit("regression", reg)


def timing():
    twins = []
    for group in sorted((root / "eval").iterdir()):
        if not group.is_dir():
            continue
        logs = [f.read_text().split() for f in sorted(group.glob("*/log"))]
        assert all(t[0] == "D2" for t in logs), group
        twins.append(dict(drill=group.name, runs=len(logs), decisions=sum(int(t[1]) for t in logs)))
    emit("twins", twins)
    result = []
    for bank in ["eval/real-g", "eval/real-d", "eval/called-d", "eval/called-c"]:
        rows = list(read(bank, "windows"))
        for name in routes + ["breaks"]:
            g = [r for r in rows if (route(r) != "go" if name == "breaks" else route(r) == name)]
            seen = [r for r in g if int(r["open"]) and not int(r["changed"])]
            clean = [r for r in seen if not int(r["avoided"]) and not int(r["impeded"])]

            def rates(data):
                return [float(r["on_clock"]) for r in data]

            result.append(
                dict(
                    build=bank,
                    route=name,
                    starts=len(g),
                    opened=sum(int(r["open"]) for r in g),
                    unchanged=len(seen),
                    within=sum(x <= 1 for x in rates(seen)),
                    clean=len(clean),
                    clean_within=sum(x <= 1 for x in rates(clean)),
                    median_m=median(rates(seen)) if seen else None,
                )
            )
    emit("windows", result)
    trials = {}
    for f in sorted((root / "speed").glob("*.csv")):
        with f.open() as fp:
            item = next(csv.DictReader(fp))
        trial, fixture, n = f.stem.split("-")
        trials[fixture, int(n), trial] = item
    if trials:
        times = []
        for fixture, i, build in sorted(trials):
            if build == "base":
                a, b = (trials[fixture, i, t] for t in ("base", "eval"))
                times.append(
                    dict(
                        fixture=fixture,
                        trial=i,
                        seconds=b["seconds"],
                        base_decisions=a["decisions"],
                        decisions=b["decisions"],
                        base_cpu=a["cpu_s"],
                        cpu=b["cpu_s"],
                        ratio=float(b["cpu_s"]) / float(a["cpu_s"]),
                    )
                )
        emit("cpu", times)


if __name__ == "__main__":
    report()
    timing()
