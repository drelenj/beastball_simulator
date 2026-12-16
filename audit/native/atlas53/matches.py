"""Offline reducers for the fixed, paired four-game panel."""

from collections import Counter, defaultdict
from statistics import mean, median, stdev
from math import sqrt
import csv
from audit.native.atlas52.observe import load
from audit.native.atlas52.outcomes import flight
from .sample import ARMS, ROOT


def csv_table(name, rows):
    with (ROOT / name).open("w") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def panel(values):
    return (
        f"{mean(values):.2f} ± {stdev(values) / sqrt(len(values)):.2f}"
        if len(values) > 1
        else f"{values[0]:.2f}"
        if values
        else "—"
    )


def comparison(lines, title, data):
    lines.extend(
        [
            "",
            "## " + title,
            "",
            "|Measure|PC7R|GZ|GZP|GZ − PC7R|GZP − GZ|GZP − PC7R|",
            "|---|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for key in sorted(set().union(*(set(row) for row in data.values()))):
        cols = [[data[arm, i].get(key, 0) for i in range(1, 5)] for arm in ARMS]
        lines.append(
            "|"
            + key
            + "|"
            + "|".join(panel([x for x in v if x is not None]) for v in cols)
            + "|"
            + "|".join(
                panel(
                    [
                        b - a
                        for a, b in zip(cols[i], cols[j])
                        if a is not None and b is not None
                    ]
                )
                for i, j in ((0, 1), (1, 2), (0, 2))
            )
            + "|"
        )


def game(g, arm, seed, exposure, throws, delay):
    box = g["box_score"]["teams"]
    events = g["official"]
    keepers = {
        p["player"] for p in g["box_score"]["players"] if p["legacy_position"] == "KPR"
    }
    metrics = {
        k: sum(t[k] for t in box) / 2
        for k in (
            "points",
            "possessions",
            "interceptions",
            "passes_attempted",
            "passes_completed",
            "turnovers",
            "loose_ball_recoveries",
        )
    }
    metrics["wall s/game"] = g["wall"]
    types = sum((Counter(t["turnovers_by_type"]) for t in box), Counter())
    assert sum(types.values()) == 2 * metrics["turnovers"]
    for k, v in types.items():
        metrics["TO " + k] = v / 2
    by = defaultdict(Counter)
    for who, label, r in g["live"]:
        exposure.append(dict(arm=arm, seed=seed, actor=who, state=label, **r))
        by[label].update(r)
    vis = {label: 100 * c["both"] / c["ms"] for label, c in by.items()}
    fs = {f["id"]: f for f in g["flights"]}
    loose = Counter()
    for i, e in enumerate(events):
        if e["event"] != "release":
            continue
        k = e["data"]["kind"]
        if k not in ("pass", "shot", "loose"):
            continue
        outcome, j = flight(events, i, keepers, g["ground"])
        assert j is not None
        end = events[j]
        owner = end["data"]["player"] if end["event"] == "control" else None
        if k == "loose" or outcome in (
            "loose_own",
            "loose_opponent",
            "saved_loose",
            "blocked",
        ):
            winner = (
                "unsecured"
                if not owner
                else "own"
                if owner[0] == e["data"]["player"][0]
                else "opponent"
            )
            if (
                k == "loose"
                or outcome in ("loose_own", "loose_opponent", "saved_loose")
                or (
                    outcome == "blocked"
                    and any(
                        z["event"] == "touch" and z["t_ms"] < end["t_ms"]
                        for z in events[i + 1 : j]
                    )
                )
            ):
                loose[k + " " + winner] += 1
        if k == "loose":
            continue
        f = fs[e["id"]]
        complete = outcome in ("target", "other_teammate")
        band = (
            int(f["length"] // (5 if k == "pass" else 10))
            if f["length"] is not None
            else -1
        )
        roles = {"defence": f["defenders"], "keeper": [f["keeper"]]}
        if f["target"]:
            roles["intended"] = [f["target"]]
        if owner:
            roles["next_control"] = [owner]
            roles["receiver" if owner[0] == f["actor"][0] else "defender_control"] = [
                owner
            ]
        stoppers = {
            z["data"]["player"]
            for z in events[i + 1 : j + 1]
            if z["event"] in ("touch", "keeper_contact", "control")
            and z["data"]["player"][0] != f["actor"][0]
        }
        if stoppers:
            roles["defender_contact"] = sorted(stoppers)
        duration = end["t_ms"] - e["t_ms"]
        for group, ids in roles.items():
            for who in ids:
                value = f["sightings"].get(who)
                delay[arm, seed, k, group].append(
                    value if value is not None and value <= duration else None
                )
        throws.append(
            dict(
                arm=arm,
                seed=seed,
                id=f["id"],
                action=k,
                length=f["length"],
                bin=band,
                outcome=outcome,
                completion=int(complete),
                first_teammate=int(
                    owner is not None and owner != f["actor"] and owner[0] == f["actor"][0]
                ),
                score=int(outcome == "goal"),
                duration_ms=duration,
                control=owner or "",
                target=f["target"] or "",
            )
        )
    for k, v in loose.items():
        metrics["Loose " + k.replace("loose ", "fumble ")] = v / 2
    for label in ("own", "opponent", "unsecured"):
        metrics["Loose all " + label] = (
            sum(n for k, n in loose.items() if k.endswith(" " + label)) / 2
        )
    return metrics, vis


def report():
    expo = []
    throws = []
    delay = defaultdict(list)
    stats = {}
    vision = {}
    text = [
        "# Garvian Guardians vs Ala Apex",
        "",
        "PC7R is FINAL5_K10_PC7R. GZ adds gaze, GZP adds gaze and pitch. Means ± SE across four seeds. Differences pair the same seeds. See [definitions](README.md).",
        "",
        "|Arm|Seed|Score|Possessions per team|Interceptions per team|Wall s|",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for arm in ARMS:
        for i in range(1, 5):
            g = load(ROOT / "games" / f"{arm}-{i}.gz")
            assert (g["status"], g["invariants"]) == ("final", "passed")
            stats[arm, i], vision[arm, i] = game(g, arm, i, expo, throws, delay)
            r = stats[arm, i]
            text.append(
                f"|{arm}|{i}|{g['score']['A']}–{g['score']['B']}|{r['possessions']}|{r['interceptions']}|{g['wall']:.1f}|"
            )
    for s in vision.values():
        for k in set().union(*vision.values()):
            s.setdefault(k, None)
    comparison(text, "Per team per game unless indicated", stats)
    comparison(text, "Outside both cone and radar, % of live athlete time", vision)
    csv_table("exposure.csv", expo)
    csv_table("flights.csv", throws)
    csv_table(
        "games.csv",
        [
            dict(
                arm=a,
                seed=i,
                **{
                    k: stats[a, i].get(k, 0)
                    for k in sorted(set().union(*stats.values()))
                },
            )
            for a, i in stats
        ],
    )
    detail = []
    text += [
        "",
        "## Time to first visible frame",
        "",
        "All flight–athlete pairs, including unsighted pairs. Delay in ms, conditional on a sighting through the outcome. Mean ± SE uses game means.",
        "",
        "|Action|Group|Arm|Pairs|Seen|Seen %|Median ms|Mean ms ± SE|",
        "|---|---|---|---:|---:|---:|---:|---:|",
    ]
    for action, group in sorted({k[2:] for k in delay}):
        for a in ARMS:
            allvals = []
            means = []
            for i in range(1, 5):
                vals = delay[a, i, action, group]
                good = [x for x in vals if x is not None]
                allvals += vals
                if good:
                    means.append(mean(good))
                detail.append(
                    dict(
                        arm=a,
                        seed=i,
                        action=action,
                        group=group,
                        n=len(vals),
                        seen=len(good),
                        median_ms=median(good) if good else None,
                        mean_ms=mean(good) if good else None,
                    )
                )
            good = [x for x in allvals if x is not None]
            if allvals:
                text.append(
                    f"|{action}|{group}|{a}|{len(allvals)}|{len(good)}|{100 * len(good) / len(allvals):.2f}|{median(good) if good else '—'}|{panel(means)}|"
                )
    csv_table("sightings.csv", detail)
    for action, rate, width in [
        ("pass", "completion", 5),
        ("pass", "first_teammate", 5),
        ("shot", "score", 10),
    ]:
        text += [
            "",
            "## " + {
                "completion": "Pass completion",
                "first_teammate": "First control by a teammate after a pass",
                "score": "Shot conversion",
            }[rate] + " by release distance",
            "",
            "First control by a teammate / releases (pooled %), including loose recoveries and excluding self-recoveries."
            if rate == "first_teammate"
            else "Successes / releases (pooled %). Rates use RB-3.52 terminal outcomes.",
            "",
            "|Metres|PC7R|GZ|GZP|",
            "|---|---:|---:|---:|",
        ]
        for b in sorted({r["bin"] for r in throws if r["action"] == action}) + ["all"]:
            line = (
                "|"
                + (
                    f"{width * b}–<{width * (b + 1)}"
                    if isinstance(b, int) and b >= 0
                    else "unknown"
                    if b == -1
                    else b
                )
                + "|"
            )
            for a in ARMS:
                sub = [
                    r[rate]
                    for r in throws
                    if r["arm"] == a
                    and r["action"] == action
                    and (b == "all" or r["bin"] == b)
                ]
                line += (
                    f"{sum(sub)} / {len(sub)} ({mean(sub) * 100:.2f}%)" if sub else "—"
                ) + "|"
            text.append(line)
    (ROOT / "MATCHES.md").write_text("\n".join(text) + "\n")


if __name__ == "__main__":
    report()
